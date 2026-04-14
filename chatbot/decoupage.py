# decoupage_amelioré.py - Version améliorée pour les normes ISO

import os
import re
import pdfplumber
from langchain_community.document_loaders import Docx2txtLoader
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

def clean_iso_text(text):
    """
    Nettoyage spécifique pour les documents ISO
    """
    lines = text.split('\n')
    cleaned_lines = []
    
    # Patterns spécifiques ISO à supprimer
    iso_patterns = [
        r'^© ISO \d{4} – Tous droits réservés$',
        r'^\d+ © ISO \d{4} – Tous droits réservés$',
        r'^ISO.*\(F\)$',
        r'^ISO 9000:2015\(F\)$',
        r'^ISO 9001:2015\(F\)$',
        r'^ISO/FDIS.*$',
        r'^NORME INTERNATIONALE$',
        r'^PROJET FINAL$',
        r'^Systèmes de management de la qualité.*$',
        r'^Quality management systems.*$',
        r'^Numéro de référence$',
        r'^.*\.{10,}\d+$',  # Lignes avec points et numéros
        r'^Page \d+$',
        r'^\d+$',  # Numéros de page seuls
        r'^ISO copyright office$',
        r'^DOCUMENT PROTÉGÉ PAR COPYRIGHT$',
        r'^Case postale.*$',
        r'^Tel\. \+.*$',
        r'^Fax \+.*$',
        r'^E-mail.*$',
        r'^Web www\.iso\.org$',
    ]
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        should_remove = False
        
        # Vérifier les patterns ISO
        for pattern in iso_patterns:
            if re.match(pattern, line):
                should_remove = True
                break
        
        # Vérifier les lignes trop courtes (probablement du bruit)
        if not should_remove and len(line) < 3:
            should_remove = True
        
        # Vérifier les lignes qui sont principalement des symboles
        if not should_remove and len(line) > 2:
            symbol_count = sum(1 for c in line if c in '.-*©®™')
            if symbol_count / len(line) > 0.3:
                should_remove = True
        
        # Garder uniquement les lignes pertinentes
        if not should_remove:
            # Nettoyer les espaces multiples
            line = re.sub(r'\s+', ' ', line)
            cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines)

def extract_iso_sections_from_pdf(file_path):
    """
    Extrait les sections spécifiques aux normes ISO des PDF
    """
    print(f"  🔍 Extraction des sections ISO...")
    
    try:
        sections = []
        
        with pdfplumber.open(file_path) as pdf:
            full_text = ""
            
            # Extraire tout le texte
            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                if text:
                    # Ajouter un marqueur de page
                    full_text += f"\n[Page {page_num}]\n{text}\n"
        
        # Nettoyer le texte
        cleaned_text = clean_iso_text(full_text)
        
        # Détection des sections ISO spécifiques
        # Pattern pour les sections numérotées (ex: "4 Contexte de l'organisation")
        section_patterns = [
            # Pattern principal pour les sections ISO
            (r'^(\d+(?:\.\d+)*)\s+(.+)$', 'section'),
            # Pattern pour les titres principaux
            (r'^([A-Z][A-Za-zÀ-ž\s\-]{10,})$', 'title'),
            # Pattern pour les annexes
            (r'^(Annexe\s+[A-Z])\s+(.+)$', 'annexe'),
        ]
        
        lines = cleaned_text.split('\n')
        current_section = ""
        current_content = []
        current_section_num = ""
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            found_section = False
            section_type = None
            section_num = ""
            section_title = ""
            
            # Vérifier chaque pattern
            for pattern, s_type in section_patterns:
                match = re.match(pattern, line)
                if match:
                    if s_type == 'section':
                        section_num = match.group(1)
                        section_title = match.group(2)
                        # Vérifier que ce n'est pas un faux positif
                        if len(section_title) > 3 and not any(x in section_title for x in ['©', 'ISO', 'Page']):
                            found_section = True
                            section_type = s_type
                            break
                    elif s_type == 'title':
                        section_title = match.group(1)
                        # Vérifier que ce n'est pas un en-tête
                        if len(section_title.split()) > 1 and len(section_title) < 100:
                            found_section = True
                            section_type = s_type
                            break
                    elif s_type == 'annexe':
                        found_section = True
                        section_type = s_type
                        section_title = line
                        break
            
            if found_section:
                # Sauvegarder la section précédente si elle a du contenu
                if current_content and current_section:
                    content = '\n'.join(current_content)
                    if content.strip() and len(content.strip()) > 100:
                        sections.append({
                            'title': current_section,
                            'content': content,
                            'section_num': current_section_num
                        })
                
                # Commencer une nouvelle section
                current_section = section_title
                current_section_num = section_num if section_num else ""
                current_content = []
            else:
                # Ajouter au contenu de la section actuelle
                # Filtrer les lignes de bruit
                if (len(line) > 20 and 
                    not line.startswith('[') and 
                    '©' not in line and 
                    'ISO' not in line):
                    current_content.append(line)
        
        # Sauvegarder la dernière section
        if current_content and current_section:
            content = '\n'.join(current_content)
            if content.strip() and len(content.strip()) > 100:
                sections.append({
                    'title': current_section,
                    'content': content,
                    'section_num': current_section_num
                })
        
        # Filtrer les sections pertinentes pour ISO
        filtered_sections = []
        iso_keywords = ['management', 'qualité', 'exigence', 'processus', 'amélioration', 
                       'client', 'risque', 'conformité', 'audit', 'documentation']
        
        for section in sections:
            content_lower = section['content'].lower()
            title_lower = section['title'].lower()
            
            # Garder les sections qui contiennent des mots-clés ISO
            if any(keyword in content_lower or keyword in title_lower for keyword in iso_keywords):
                filtered_sections.append(section)
            # Ou les sections numérotées (probablement des sections ISO)
            elif section['section_num'] and re.match(r'^\d+(\.\d+)*$', section['section_num']):
                filtered_sections.append(section)
        
        print(f"  ✅ {len(filtered_sections)} sections ISO identifiées")
        return filtered_sections
        
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        return []

def extract_procedure_sections_from_docx(file_path):
    """
    Extrait les sections des procédures DOCX
    """
    print(f"  📝 Extraction des sections de procédure...")
    
    try:
        loader = Docx2txtLoader(file_path)
        docs = loader.load()
        
        if not docs:
            return []
        
        full_text = docs[0].page_content
        
        # Détection des sections de procédure
        sections = []
        lines = full_text.split('\n')
        current_section = ""
        current_content = []
        
        # Patterns pour les titres de procédure
        procedure_patterns = [
            r'^(\d+\s+[A-Z][A-Z\s\']+)$',  # 1 OBJET, 2 DOMAINE D'APPLICATION
            r'^([A-Z][A-Z\s\&]+)$',  # DOCUMENTS DE RÉFÉRENCE
            r'^([A-Z][a-zÀ-ž\s]+:)$',  # Titres avec deux-points
            r'^(\d+\.\d+\s+[A-Z])',  # 7.1 Détection...
        ]
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            is_section_title = False
            section_title = ""
            
            # Vérifier les patterns de procédure
            for pattern in procedure_patterns:
                match = re.match(pattern, line)
                if match:
                    is_section_title = True
                    section_title = match.group(1) if match.groups() else line
                    break
            
            # Vérifier aussi les lignes en majuscules (titres de procédure)
            if not is_section_title and line.isupper() and 2 <= len(line.split()) <= 6:
                is_section_title = True
                section_title = line
            
            if is_section_title:
                # Sauvegarder la section précédente
                if current_content and current_section:
                    content = '\n'.join(current_content)
                    if content.strip():
                        sections.append({
                            'title': current_section,
                            'content': content
                        })
                
                # Nouvelle section
                current_section = section_title
                current_content = []
            elif current_section:
                # Ajouter au contenu
                current_content.append(line)
        
        # Dernière section
        if current_content and current_section:
            content = '\n'.join(current_content)
            if content.strip():
                sections.append({
                    'title': current_section,
                    'content': content
                })
        
        print(f"  ✅ {len(sections)} sections de procédure extraites")
        return sections
        
    except Exception as e:
        print(f"  ❌ Erreur: {e}")
        return []

def process_documents(directory_path):
    """
    Traite tous les documents du répertoire
    """
    all_documents = []
    
    for filename in os.listdir(directory_path):
        file_path = os.path.join(directory_path, filename)
        
        if filename.endswith('.pdf'):
            print(f"\n📄 Traitement PDF: {filename}")
            sections = extract_iso_sections_from_pdf(file_path)
            
            for i, section in enumerate(sections):
                doc = Document(
                    page_content=clean_iso_text(section['content']),
                    metadata={
                        'source': filename,
                        'file_type': 'pdf',
                        'section': section['title'],
                        'section_num': section.get('section_num', ''),
                        'doc_type': 'norme_iso'
                    }
                )
                all_documents.append(doc)
        
        elif filename.endswith('.docx'):
            print(f"\n📝 Traitement DOCX: {filename}")
            sections = extract_procedure_sections_from_docx(file_path)
            
            for i, section in enumerate(sections):
                doc = Document(
                    page_content=clean_iso_text(section['content']),
                    metadata={
                        'source': filename,
                        'file_type': 'docx',
                        'section': section['title'],
                        'doc_type': 'procedure'
                    }
                )
                all_documents.append(doc)
    
    return all_documents

def create_smart_chunks(documents, max_chunk_size=600):
    """
    Crée des chunks intelligents basés sur la structure
    """
    all_chunks = []
    
    for doc in documents:
        content = doc.page_content
        metadata = doc.metadata.copy()
        
        # Si le contenu est court, le garder tel quel
        if len(content) <= max_chunk_size:
            all_chunks.append({
                'content': content,
                'metadata': metadata
            })
        else:
            # Découper par paragraphes
            paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
            current_chunk = []
            current_length = 0
            
            for para in paragraphs:
                para_length = len(para)
                
                if current_length + para_length > max_chunk_size and current_chunk:
                    # Sauvegarder le chunk actuel
                    chunk_text = '\n\n'.join(current_chunk)
                    chunk_metadata = metadata.copy()
                    chunk_metadata['chunk_part'] = f"{len(all_chunks) + 1}"
                    
                    all_chunks.append({
                        'content': chunk_text,
                        'metadata': chunk_metadata
                    })
                    
                    current_chunk = [para]
                    current_length = para_length
                else:
                    current_chunk.append(para)
                    current_length += para_length
            
            # Dernier chunk
            if current_chunk:
                chunk_text = '\n\n'.join(current_chunk)
                chunk_metadata = metadata.copy()
                chunk_metadata['chunk_part'] = f"{len(all_chunks) + 1}"
                
                all_chunks.append({
                    'content': chunk_text,
                    'metadata': chunk_metadata
                })
    
    return all_chunks

def main():
    # Configuration
    dossier_documents = "./documents"
    persist_directory = "./chroma_db_iso_clean"
    
    if not os.path.exists(dossier_documents):
        print(f"❌ Dossier {dossier_documents} non trouvé")
        return
    
    print("="*70)
    print("🏭 TRAITEMENT INTELLIGENT DES DOCUMENTS ISO")
    print("="*70)
    
    # 1. Traiter les documents
    documents = process_documents(dossier_documents)
    
    if not documents:
        print("🚨 Aucun document traité.")
        return
    
    print(f"\n✅ {len(documents)} sections extraites")
    
    # 2. Créer des chunks intelligents
    print("\n✂️ Création des chunks intelligents...")
    chunks = create_smart_chunks(documents, max_chunk_size=800)
    print(f"✅ {len(chunks)} chunks créés")
    
    # 3. Convertir au format LangChain
    splits = []
    for chunk in chunks:
        doc = Document(
            page_content=chunk['content'],
            metadata=chunk['metadata']
        )
        splits.append(doc)
    
    # 4. Créer la base vectorielle
    print("\n🔤 Création des embeddings...")
    
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    
    # Supprimer l'ancienne base si elle existe
    if os.path.exists(persist_directory):
        import shutil
        shutil.rmtree(persist_directory)
        print("🗑️ Ancienne base supprimée")
    
    # Créer une nouvelle base
    print("🏗️ Construction de la base ISO...")
    vectorstore = Chroma.from_documents(
        documents=splits,
        embedding=embeddings,
        persist_directory=persist_directory
    )
    
    print(f"✅ Base créée avec {len(splits)} documents")
    
    # 5. Statistiques détaillées
    print("\n📊 STATISTIQUES DÉTAILLÉES:")
    print("="*50)
    
    # Par type de document
    normes_iso = [d for d in splits if d.metadata.get('doc_type') == 'norme_iso']
    procedures = [d for d in splits if d.metadata.get('doc_type') == 'procedure']
    
    print(f"📚 Normes ISO: {len(normes_iso)} sections")
    print(f"📋 Procédures: {len(procedures)} sections")
    print(f"📑 Total: {len(splits)} documents")
    
    # Par fichier source
    sources = {}
    for doc in splits:
        source = doc.metadata.get('source', 'Inconnu')
        if source not in sources:
            sources[source] = 0
        sources[source] += 1
    
    print(f"\n📁 Répartition par fichier:")
    for source, count in sources.items():
        print(f"  - {source}: {count} sections")
    
    # Afficher des exemples de contenu
    print("\n📝 EXEMPLES DE CONTENU EXTRACTION:")
    print("="*50)
    
    # Exemples de normes ISO
    print("\n🔹 EXEMPLES DE NORMES ISO:")
    iso_examples = [d for d in splits if d.metadata.get('doc_type') == 'norme_iso']
    for i, doc in enumerate(iso_examples[:3]):
        print(f"\n{i+1}. 📄 {doc.metadata.get('source')}")
        section = doc.metadata.get('section', 'Section')
        print(f"   📑 Section: {section[:60]}...")
        print(f"   📝 Contenu: {doc.page_content[:150]}...")
    
    # Exemples de procédures
    print("\n🔹 EXEMPLES DE PROCÉDURES:")
    proc_examples = [d for d in splits if d.metadata.get('doc_type') == 'procedure']
    for i, doc in enumerate(proc_examples[:3]):
        print(f"\n{i+1}. 📝 {doc.metadata.get('source')}")
        section = doc.metadata.get('section', 'Section')
        print(f"   📑 Section: {section[:60]}...")
        print(f"   📝 Contenu: {doc.page_content[:150]}...")

def test_queries():
    """Teste des requêtes sur la base"""
    persist_directory = "./chroma_db_iso_clean"
    
    if not os.path.exists(persist_directory):
        print("❌ Base non trouvée")
        return
    
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    
    vectorstore = Chroma(
        persist_directory=persist_directory,
        embedding_function=embeddings
    )
    
    print("\n" + "="*70)
    print("🧪 TESTS DE RECHERCHE ISO")
    print("="*70)
    
    test_questions = [
        "Quelles sont les exigences de l'ISO 9001?",
        "Comment gérer les non-conformités?",
        "Qui est responsable de la gestion des formations?",
        "Qu'est-ce qu'une action corrective?",
        "Comment mettre en place un système de management de la qualité?",
        "Quelles sont les étapes d'un audit?",
        "Comment évaluer l'efficacité d'une formation?",
        "Quelle est la différence entre correction et action corrective?"
    ]
    
    for question in test_questions:
        print(f"\n🔍 QUESTION: {question}")
        print("-" * 50)
        
        results = vectorstore.similarity_search(question, k=2)
        
        for i, doc in enumerate(results):
            source = doc.metadata.get('source', 'Inconnu')
            section = doc.metadata.get('section', 'Section')
            doc_type = doc.metadata.get('doc_type', 'Type inconnu')
            
            print(f"\n📌 Résultat {i+1} ({doc_type}):")
            print(f"   📁 Fichier: {source}")
            print(f"   📑 Section: {section[:80]}...")
            print(f"   📝 Extrait: {doc.page_content[:200]}...")

if __name__ == "__main__":
    main()
    test_queries()