# chatbot_ollama.py - Chatbot RAG avec ChromaDB et Ollama local

import re
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import BaseOutputParser

class CleanOutputParser(BaseOutputParser):
    """Parser pour nettoyer la sortie du modèle"""
    def parse(self, text: str):
        text = re.sub(r'【.*?】', '', text)
        text = re.sub(r'<.*?>', '', text)
        text = text.strip()
        return text

class ChromaDBChatbot:
    def __init__(self, chroma_db_path="./chroma_db_iso_clean"):
        # Embeddings
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )
        
        # Base vectorielle ChromaDB
        self.vectorstore = Chroma(
            persist_directory=chroma_db_path,
            embedding_function=self.embeddings
        )
        
        # Modèle Ollama local
        self.llm = ChatOllama(
            model="qwen2.5:3b",  # Modèle Qwen
            temperature=0.3,
            num_ctx=4096,  # Contexte augmenté pour de meilleures réponses
            repeat_penalty=1.1
        )
        
        # Parser de sortie
        self.output_parser = CleanOutputParser()
        
        # Prompt template optimisé
        self.prompt_template = ChatPromptTemplate.from_template("""
Tu es un expert des normes ISO 9000 et 9001 et procedures. Utilise le contexte suivant pour répondre précisément à la question en français.

CONTEXTE:
{context}

QUESTION: {question}

Fournis une réponse complète et technique basée uniquement sur le contexte. Si l'information n'est pas dans le contexte, réponds simplement correctement.
 Ne mentionne pas le mot "contexte" dans ta réponse

RÉPONSE:
""")

    def get_relevant_documents(self, question, k=3, score_threshold=0.5):
        try:
            results = self.vectorstore.similarity_search_with_score(question, k=k)
            # results est une liste de tuples (doc, score)
            filtered = [doc for doc, score in results if score < score_threshold]
            return filtered
        except:
            return []

    def format_context(self, documents):
        """Formate le contexte pour le prompt"""
        if not documents:
            return "Aucun document pertinent disponible."
        
        context_parts = []
        for doc in documents:
            content = doc.page_content
            if len(content) > 500:  # Limite chaque document à 500 caractères
                content = content[:500] + "..."
            context_parts.append(content)
        
        return "\n\n".join(context_parts)

    def get_answer(self, question, k=2):
        """Génère une réponse à partir de la question"""
        # Récupérer les documents pertinents
        relevant_docs = self.get_relevant_documents(question, k=k)
        
        # Formater le contexte
        context = self.format_context(relevant_docs)
        
        # Générer la réponse
        try:
            response = self.llm.invoke(
                self.prompt_template.format(
                    context=context,
                    question=question
                )
            )
            
            # Nettoyer la réponse
            clean_response = self.output_parser.parse(response.content)
            return clean_response
            
        except Exception as e:
            return f"Erreur: {str(e)}"

def main():
    """Version ligne de commande du chatbot"""
    
    # Initialiser le chatbot
    chatbot = ChromaDBChatbot()
    
    print("🤖 Chatbot ISO 9000/9001")
    print("Tapez 'quit' pour quitter\n")
    
    while True:
        try:
            question = input("❓ Question: ").strip()
            
            if question.lower() in ['quit', 'exit', 'q']:
                print("Au revoir!")
                break
                
            if not question:
                continue
                
            # Obtenir et afficher la réponse
            answer = chatbot.get_answer(question)
            print(f"\n📝 Réponse: {answer}\n")
            
        except KeyboardInterrupt:
            print("\nAu revoir!")
            break
        except Exception as e:
            print(f"Erreur: {e}")

if __name__ == "__main__":
    main()