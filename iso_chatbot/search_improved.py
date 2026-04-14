from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

def test_recherche():
    print("🧪 TEST DE LA BASE VECTORIELLE")
    
    try:
        # Charger la base
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )
        
        vectorstore = FAISS.load_local(
            "iso_vector_db", 
            embeddings, 
            allow_dangerous_deserialization=True
        )
        
        print("✅ Base vectorielle chargée avec succès!")
        
        # Test de recherche
        questions_test = [
            "Qu'est-ce que l'ISO 9000?",
            "Quels sont les principes du management de la qualité?",
            "Comment gérer les non-conformités?",
            "Le but des Normes ISO dans l'entreprise"
        ]
        
        for question in questions_test:
            print(f"\n🔍 Recherche: '{question}'")
            docs = vectorstore.similarity_search(question, k=2)
            
            for i, doc in enumerate(docs):
                print(f"   📚 Résultat {i+1} (Source: {doc.metadata['source']}):")
                print(f"      {doc.page_content[:150]}...")
                
    except Exception as e:
        print(f"❌ Erreur: {e}")
        print("💡 Assurez-vous d'avoir d'abord exécuté ingest_final_corrected.py")

if __name__ == "__main__":
    test_recherche()