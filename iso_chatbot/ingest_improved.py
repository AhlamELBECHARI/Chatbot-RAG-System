# ingest_simple.py - Support PDF + DOCX (version corrigée)
import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document  # ← Import correct
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from docx import Document as DocxDocument


def charger_docx(chemin_fichier):
    """Charge un fichier DOCX et retourne une liste de Document LangChain"""
    try:
        doc = DocxDocument(chemin_fichier)
        texte_complet = "\n".join([para.text for para in doc.paragraphs])
        
        # Créer un Document LangChain
        return [Document(page_content=texte_complet, metadata={"source": os.path.basename(chemin_fichier)})]
    except Exception as e:
        print(f"❌ Erreur DOCX {chemin_fichier}: {e}")
        return []


def charger_pdf(chemin_fichier):
    """Charge un fichier PDF"""
    try:
        loader = PyPDFLoader(chemin_fichier)
        docs = loader.load()
        
        for doc in docs:
            doc.metadata["source"] = os.path.basename(chemin_fichier)
        
        return docs
    except Exception as e:
        print(f"❌ Erreur PDF {chemin_fichier}: {e}")
        return []


def main():
    # 1. Vérifier le dossier
    dossier_pdfs = "./dossier_pdfs"
    
    if not os.path.exists(dossier_pdfs):
        print(f"❌ Dossier {dossier_pdfs} non trouvé")
        return
    
    # 2. Chercher tous les fichiers (PDF + DOCX)
    fichiers = [f for f in os.listdir(dossier_pdfs) 
                if f.endswith(('.pdf', '.docx', '.doc'))]
    
    if not fichiers:
        print("❌ Aucun PDF/DOCX trouvé dans './dossier_pdfs/'")
        return
    
    print(f"📚 Fichiers trouvés: {fichiers}")
    
    # 3. Charger les documents
    documents = []
    
    for fichier in fichiers:
        chemin_complet = os.path.join(dossier_pdfs, fichier)
        
        if fichier.endswith('.pdf'):
            docs = charger_pdf(chemin_complet)
            if docs:
                documents.extend(docs)
                print(f"✅ {fichier}: {len(docs)} pages (PDF)")
        
        elif fichier.endswith(('.docx', '.doc')):
            docs = charger_docx(chemin_complet)
            if docs:
                documents.extend(docs)
                print(f"✅ {fichier}: {len(docs)} document(s) (DOCX)")
    
    if not documents:
        print("🚨 Aucun document chargé.")
        return
    
    # 4. Découpage
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len
    )
    
    splits = text_splitter.split_documents(documents)
    print(f"✂️ {len(splits)} chunks créés")
    
    # 5. Embeddings et stockage
    print("🔤 Création des embeddings...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    
    vectorstore = FAISS.from_documents(splits, embeddings)
    vectorstore.save_local("iso_vector_db")
    
    print(f"""
🎉 BASE VECTORIELLE CRÉÉE!
📍 Emplacement: iso_vector_db
📊 Documents: {len(documents)} fichiers → {len(splits)} chunks
    """)


if __name__ == "__main__":
    main()