import os
import json
import re
from typing import List, Dict, Any, Tuple
from groq import Groq
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import BaseOutputParser
from dotenv import load_dotenv

load_dotenv()

class CleanOutputParser(BaseOutputParser):
    """Parser pour nettoyer la sortie du modèle"""
    def parse(self, text: str):
        text = re.sub(r'【.*?】', '', text)
        text = re.sub(r'<.*?>', '', text)
        text = text.strip()
        return text

class ComplianceOutputParser(BaseOutputParser):
    """Parser spécifique pour l'analyse de conformité ISO"""
    def parse(self, text: str):
        # Nettoyer le texte
        text = re.sub(r'【.*?】', '', text)
        text = re.sub(r'<.*?>', '', text)
        text = text.strip()
        
        # Extraire les sections selon le format attendu
        result = {
            "EXIGENCE": "",
            "RESUME": "",
            "CONFORMITE": "",
            "JUSTIFICATION": "",
            "ACTIONS": ""
        }
        
        lines = text.split('\n')
        current_field = None
        
        for line in lines:
            line = line.strip()
            
            # Détecter les champs
            if line.startswith('EXIGENCE:'):
                current_field = 'EXIGENCE'
                result[current_field] = line.replace('EXIGENCE:', '').strip()
            elif line.startswith('RESUME:'):
                current_field = 'RESUME'
                result[current_field] = line.replace('RESUME:', '').strip()
            elif line.startswith('CONFORMITE:'):
                current_field = 'CONFORMITE'
                result[current_field] = line.replace('CONFORMITE:', '').strip()
            elif line.startswith('JUSTIFICATION:'):
                current_field = 'JUSTIFICATION'
                result[current_field] = line.replace('JUSTIFICATION:', '').strip()
            elif line.startswith('ACTIONS:'):
                current_field = 'ACTIONS'
                result[current_field] = line.replace('ACTIONS:', '').strip()
            elif current_field and line:
                # Ajouter aux champs multi-lignes
                result[current_field] += ' ' + line
        
        # Nettoyer chaque champ
        for key in result:
            result[key] = re.sub(r'\s+', ' ', result[key]).strip()
        
        return result

class ISO_RAG_System:
    def __init__(self, vector_db_path="./chroma_db_iso_clean"):
        # Initialiser le client Groq
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        
        # Modèle Groq rapide
        self.model = "llama-3.3-70b-versatile"
        
        # Charger la base vectorielle
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )
        
        self.vectorstore = Chroma(
            persist_directory=vector_db_path,
            embedding_function=self.embeddings
        )
        
        # Parsers
        self.output_parser = CleanOutputParser()
        self.compliance_parser = ComplianceOutputParser()
        
        # Prompt template pour Q&A
        self.prompt_template = ChatPromptTemplate.from_template("""
Tu es un expert des normes ISO 9000 et 9001. Utilise le contexte suivant pour répondre précisément à la question en français.

CONTEXTE:
{context}

QUESTION: {question}

Fournis une réponse complète et technique basée uniquement sur le contexte. Si l'information n'est pas dans le contexte, réponds simplement correctement.
 Ne mentionne pas le mot "contexte" dans ta réponse
                                                                
RÉPONSE:
""")
        
        # Template de prompt pour conformité
        self.compliance_prompt_template = """Tu es un auditeur expert ISO 9001:2015. 
Analyse le texte suivant et évalue sa conformité avec la norme ISO 9001:2015.

CONTEXTE ISO 9001:
{context}

TEXTE À ANALYSER:
{section}

ÉVALUATION À FOURNIR (FORMAT EXACT À RESPECTER):

EXIGENCE: [référence ISO 9001 complète, ex: "ISO 9001:2015 - § 7.2 a)"]
RESUME: [1-2 phrases]
CONFORMITE: [UNIQUEMENT: Oui, Non ou Partiel]
JUSTIFICATION: [3-5 phrases]
ACTIONS: [2-4 actions spécifiques avec • devant chaque action]

EXEMPLE DE RÉPONSE CORRECTE:
EXIGENCE: ISO 9001:2015 - § 7.2 a)
RESUME: L'organisme doit déterminer les compétences nécessaires du personnel.
CONFORMITE: Oui
JUSTIFICATION: Le texte détaille clairement l'identification des besoins en formation via des entretiens et audits.
ACTIONS: • Mettre en place un système de suivi des compétences
• Actualiser annuellement le plan de formation

Réponds maintenant pour le texte fourni:"""
        
        # Wrapper LLM pour compatibilité
        self.llm = GroqLLMWrapper(self.client, self.model)
    
    def get_relevant_documents(self, question: str, k: int = 2) -> List[Document]:
        """Récupère les documents pertinents depuis ChromaDB"""
        try:
            query_terms = [
                "ISO 9001:2015",
                "système management qualité",
                "exigence",
                "conformité"
            ]
            
            enhanced_query = f"{question} {' '.join(query_terms)}"
            
            docs_with_scores = self.vectorstore.similarity_search_with_score(
                enhanced_query, 
                k=k * 2
            )
            
            filtered_docs = []
            for doc, score in docs_with_scores:
                if score > 0.3:
                    filtered_docs.append(doc)
            
            return filtered_docs[:k] if len(filtered_docs) >= k else filtered_docs
            
        except Exception as e:
            print(f"Erreur recherche: {e}")
            return []
    
    def format_context(self, documents: List[Document]) -> str:
        """Formate le contexte pour le prompt"""
        if not documents:
            return "Aucun document pertinent disponible."
        
        context_parts = []
        for doc in documents:
            content = doc.page_content
            if len(content) > 500:
                content = content[:500] + "..."
            context_parts.append(content)
        
        return "\n\n".join(context_parts)
    
    def get_answer(self, question: str, k: int = 5) -> str:
        """Génère une réponse à partir de la question"""
        relevant_docs = self.get_relevant_documents(question, k=k)
        context = self.format_context(relevant_docs)
        
        try:
            # Créer le message pour Groq
            prompt_input = self.prompt_template.format(
                context=context,
                question=question
            )
            
            # Appel à Groq
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Tu es un expert ISO 9001 et 9000 et les procedures. Réponds en français uniquement."},
                    {"role": "user", "content": prompt_input}
                ],
                temperature=0.3,
                max_completion_tokens=2048,
                top_p=0.9,
            )
            
            clean_response = self.output_parser.parse(response.choices[0].message.content)
            return clean_response
            
        except Exception as e:
            return f"Erreur: {str(e)}"
    
    def analyze_compliance(self, section: str, k: int = 3) -> dict:
        """Analyse une section pour la conformité ISO 9001"""
        # 1. Récupérer le contexte ISO
        docs = self.get_relevant_documents(section, k)
        context = self.format_context(docs)
        
        # 2. Créer le prompt
        prompt = self.compliance_prompt_template.format(
            context=context,
            section=section
        )
        
        try:
            # 3. Appeler Groq API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Tu es un auditeur ISO 9001 certifié."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_completion_tokens=1024,
                top_p=0.9,
            )
            
            response_text = response.choices[0].message.content
            print(f"DEBUG - Réponse LLM brute: {response_text[:200]}...")  # Debug
            
            # 4. Parser la réponse
            parsed = self.compliance_parser.parse(response_text)
            print(f"DEBUG - Parsed: {parsed}")  # Debug
            
            # Validation et formatage
            if not parsed["EXIGENCE"] or parsed["EXIGENCE"] == "":
                parsed["EXIGENCE"] = "Non déterminé"
                parsed["RESUME"] = "N/A"
                parsed["CONFORMITE"] = "Non évalué"
                parsed["JUSTIFICATION"] = "N/A"
                parsed["ACTIONS"] = "Aucune action"
            else:
                # Standardiser la conformité
                conformite = parsed["CONFORMITE"].upper()
                if "OUI" in conformite:
                    parsed["CONFORMITE"] = "Oui"
                elif "NON" in conformite:
                    parsed["CONFORMITE"] = "Non"
                elif "PARTIEL" in conformite:
                    parsed["CONFORMITE"] = "Partiel"
                else:
                    parsed["CONFORMITE"] = "Non évalué"
            
            return parsed
            
        except Exception as e:
            print(f"Erreur analyse conformité: {e}")
            return {
                "EXIGENCE": "Non déterminé",
                "RESUME": "N/A",
                "CONFORMITE": "Non évalué",
                "JUSTIFICATION": "N/A",
                "ACTIONS": "Aucune action"
            }
    
    def rechercher_contexte(self, question: str, k: int = 4) -> Tuple[List[str], List[str]]:
        """Recherche les documents pertinents pour une question"""
        try:
            query_terms = [
                "ISO 9001:2015",
                "système management qualité",
                "exigence",
                "conformité"
            ]
            
            enhanced_query = f"{question} {' '.join(query_terms)}"
            
            docs_with_scores = self.vectorstore.similarity_search_with_score(
                enhanced_query, 
                k=k * 2
            )
            
            filtered_docs = []
            for doc, score in docs_with_scores:
                if score > 0.3:
                    filtered_docs.append(doc)
            
            docs = filtered_docs[:k] if len(filtered_docs) >= k else filtered_docs
            
            contextes = []
            sources = []
            
            for doc in docs:
                content = doc.page_content.strip()
                if len(content) > 100:
                    contextes.append(content)
                    source_info = f"{doc.metadata.get('source', 'Inconnu')} - {doc.metadata.get('section', 'Section inconnue')}"
                    if doc.metadata.get('section_num'):
                        source_info += f" ({doc.metadata.get('section_num')})"
                    sources.append(source_info)
            
            if len(contextes) < 2:
                fallback_docs = self.vectorstore.similarity_search(question, k=3)
                for doc in fallback_docs:
                    if doc not in docs:
                        contextes.append(doc.page_content[:500])
                        sources.append(f"{doc.metadata.get('source', 'Inconnu')} (recherche élargie)")
            
            return contextes, sources
            
        except Exception as e:
            print(f"Erreur recherche: {e}")
            return [], []
    
    def nettoyer_reponse(self, texte: str) -> str:
        """Nettoie la réponse pour retirer le raisonnement interne"""
        texte = re.sub(r'<think>.*?</think>', '', texte, flags=re.DOTALL | re.IGNORECASE)
        texte = re.sub(r'</?think>', '', texte, flags=re.IGNORECASE)
        
        patterns_a_supprimer = [
            r'^.*?(je vais|je dois|je pense|je crois|premièrement|d\'abord|tout d\'abord).*?\n',
            r'^.*?(ok|alors|donc|ainsi).*?\n',
            r'^\s*analyse\s*:.*?\n',
            r'^\s*réflexion\s*:.*?\n'
        ]
        
        for pattern in patterns_a_supprimer:
            texte = re.sub(pattern, '', texte, flags=re.IGNORECASE | re.MULTILINE)
        
        texte = re.sub(r'\n\s*\n\s*\n', '\n\n', texte)
        texte = texte.strip()
        
        return texte
    
    def generer_reponse(self, question: str, contextes: List[str]) -> str:
        """Génère une réponse en utilisant le client Groq natif"""
        if not contextes:
            return "Je n'ai pas trouvé d'information pertinente dans la base de données ISO."
        
        contexte_text = "\n\n".join([f"[Document {i+1}]: {ctx}" for i, ctx in enumerate(contextes[:3])])
        
        system_prompt = """Vous êtes un expert en normes ISO 9001:2015.
            INSTRUCTIONS STRICTES :
            1. Répondez UNIQUEMENT en français
            2. Structurez votre réponse avec des paragraphes clairs et des listes à puces
            3. Basez-vous EXCLUSIVEMENT sur le contexte fourni
            4. NE PAS inclure de raisonnement interne, de balises XML, ou de texte comme "<think>"
            5. Commencez directement par la réponse à la question
            6. Soyez concis et factuel

            Formatez votre réponse comme suit :
            - Titre principal
            - Paragraphes structurés
            - Listes à puces si nécessaire
            - Sources mentionnées à la fin

            NE JAMAIS COMMENCER PAR : "D'après le contexte" ou "Voici la réponse". Commencez directement par le contenu."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"CONTEXTE ISO:\n{contexte_text}\n\nQUESTION: {question}\n\nRÉPONSE:"}
        ]
        
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.3,
                max_completion_tokens=1024,
                top_p=0.9,
                stream=False,
                stop=None
            )
            
            response_text = completion.choices[0].message.content
            response_text = response_text.strip()
            
            if '<think>' in response_text.lower() and '</think>' in response_text.lower():
                parts = response_text.lower().split('</think>')
                if len(parts) > 1:
                    response_text = parts[1].strip()
            
            response_text = re.sub(r'(\w+)\1{2,}', r'\1', response_text)
            response_text = self.nettoyer_reponse(response_text)
            return response_text
            
        except Exception as e:
            return f"Erreur lors de la génération: {str(e)}"
    
    def ask_question_stream(self, question: str, k: int = 3):
        """Version streaming pour une réponse en temps réel"""
        contextes, sources = self.rechercher_contexte(question, k)
        
        if not contextes:
            yield "data: Je n'ai pas trouvé d'information pertinente.\n\n"
            return
        
        contexte_text = "\n\n".join([f"[Document {i+1}]: {ctx}" for i, ctx in enumerate(contextes[:2])])
        
        messages = [
            {"role": "system", "content": "Expert ISO 9001:2015. Répondez avec précision basée sur le contexte."},
            {"role": "user", "content": f"CONTEXTE:\n{contexte_text}\n\nQUESTION: {question}"}
        ]
        
        try:
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.6,
                max_completion_tokens=2048,
                top_p=0.95,
                stream=True,
                stop=None
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield f"data: {chunk.choices[0].delta.content}\n\n"
                    
        except Exception as e:
            yield f"data: Erreur: {str(e)}\n\n"
    def segment_document_by_sections(self, text: str) -> List[str]:
        """
        Segmente un document en sections basées sur la structure ISO typique
        """
        sections = []
        
        # Diviser par lignes et nettoyer
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            # Supprimer les tableaux ASCII (lignes avec beaucoup de +, -, |)
            if re.match(r'^[\+\-\|\s]+$', line):
                continue
            # Supprimer les en-têtes de tableau simples
            if re.match(r'^\s*[-=]+\s*$', line):
                continue
            cleaned_lines.append(line)
        
        # Rejoindre les lignes
        text = '\n'.join(cleaned_lines)
        
        # 1. Chercher les sections principales par titres numérotés
        # Pattern: "1. ", "2. ", "7.1 ", etc.
        main_section_pattern = r'(\d+(?:\.\d+)*\.[\s]+[A-ZÀ-Ÿ][^\n]+(?:\n(?!\d+(?:\.\d+)*\.\s)[^\n]*)*)'
        main_sections = re.findall(main_section_pattern, text, re.IGNORECASE | re.MULTILINE)
        
        if len(main_sections) >= 3:  # Si on a trouvé une structure numérotée
            sections.extend(main_sections)
        else:
            # 2. Chercher les sections par titres en majuscules
            uppercase_pattern = r'([A-ZÀ-Ÿ][A-ZÀ-Ÿ\s]{2,}[\s]*\n(?:[^\n]+\n)*)'
            uppercase_sections = re.findall(uppercase_pattern, text)
            if uppercase_sections:
                sections.extend(uppercase_sections)
            else:
                # 3. Diviser par blocs de texte significatifs
                paragraphs = re.split(r'\n\s*\n', text)
                for para in paragraphs:
                    if len(para.strip()) > 100:  # Ignorer les paragraphes trop courts
                        sections.append(para.strip())
        
        # 4. Filtrer et nettoyer les sections
        filtered_sections = []
        iso_keywords = [
            "procédure", "formation", "compétence", "qualité", "audit",
            "document", "enregistrement", "processus", "management", 
            "système", "politique", "objectif", "risque", "amélioration",
            "satisfaction", "client", "responsabilité", "contrôle",
            "vérification", "validation", "mesure", "surveillance",
            "non-conformité", "action corrective", "préventive",
            "enregistrement", "trace", "archivage", "révision"
        ]
        
        for section in sections:
            section = section.strip()
            if len(section) < 50:
                continue
                
            # Vérifier si la section contient du contenu ISO
            section_lower = section.lower()
            has_iso_content = any(keyword in section_lower for keyword in iso_keywords)
            
            if has_iso_content:
                # Nettoyer la section
                section = re.sub(r'\s+', ' ', section)  # Normaliser les espaces
                section = re.sub(r'\[\d+\]', '', section)  # Supprimer les références [1]
                filtered_sections.append(section)
        
        print(f"🔍 Segmentation: {len(filtered_sections)} sections trouvées")
        for i, sec in enumerate(filtered_sections[:10]):
            print(f"   Section {i+1}: {sec[:150]}...")
        
        return filtered_sections[:15]  # Limiter à 15 sections max
    
    def analyze_document_compliance(self, text: str) -> List[Dict]:
        """
        Analyse complète d'un document pour conformité ISO 9001
        """
        # 1. Segmenter le document
        sections = self.segment_document_by_sections(text)
        
        if not sections:
            print("⚠️ Aucune section pertinente trouvée")
            return []
        
        results = []
        
        # 2. Analyser chaque section
        for i, section in enumerate(sections):
            print(f"\n📋 Analyse section {i+1}/{len(sections)}")
            print(f"   Longueur: {len(section)} caractères")
            
            # Ignorer les sections trop courtes ou sans contenu ISO
            if len(section) < 30:
                print("   ⏭️ Section trop courte")
                continue
            
            # 3. Analyser la conformité
            analysis = self.analyze_compliance(section, k=3)
            
            # 4. Vérifier si l'analyse est valide
            if (analysis["EXIGENCE"] != "Non déterminé" and 
                analysis["CONFORMITE"] != "Non évalué"):
                
                result = {
                    "exigence": analysis["EXIGENCE"],
                    "resume": analysis["RESUME"],
                    "conformite": analysis["CONFORMITE"],
                    "justification": analysis["JUSTIFICATION"],
                    "actions_correctives": analysis["ACTIONS"]
                }
                results.append(result)
                print(f"   ✅ Section analysée: {analysis['EXIGENCE'][:50]}...")
            else:
                print(f"   ⚠️ Section ignorée: analyse non pertinente")
        
        print(f"\n📊 Total sections analysées avec succès: {len(results)}")
        return results
    
class GroqLLMWrapper:
    """Wrapper pour adapter Groq API aux méthodes LLM attendues"""
    def __init__(self, client: Groq, model: str):
        self.client = client
        self.model = model
    
    def invoke(self, prompt_input: str):
        """Méthode compatible avec LangChain"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Tu es un expert ISO 9001. Réponds en français."},
                    {"role": "user", "content": prompt_input}
                ],
                temperature=0.4,
                max_completion_tokens=2048,
            )
            
            # Retourner un objet compatible (avec .content)
            class Response:
                def __init__(self, content):
                    self.content = content
            
            return Response(response.choices[0].message.content)
        
        except Exception as e:
            class Response:
                def __init__(self, content):
                    self.content = content
            return Response(f"Erreur: {str(e)}")