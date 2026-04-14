# rag_llama_rtx3050.py - VERSION RTX 3050 MSI ULTRA-RAPIDE
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
import os

class RAGLlamaRTX3050:
    def __init__(self, vector_db_path=r"C:\Users\msi\Downloads\iso_chatbot\iso_vector_db"):
        """Initialise le système RAG RTX 3050 MSI"""
        print("🔄 Chargement de la base vectorielle...")
        
        # Embeddings plus rapide
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"  # RTX 3050 optimisé
        )
        
        # ✅ Base vectorielle
        try:
            self.vectorstore = FAISS.load_local(
                vector_db_path,
                self.embeddings,
                allow_dangerous_deserialization=True
            )
            print("✅ Base vectorielle chargée")
        except Exception as e:
            print(f"❌ Erreur base vectorielle: {e}")
            self.vectorstore = None

        # ✅ RTX 3050 MSI DÉTECTION AUTO
        print("🔍 Détection MSI RTX 3050...")
        self.device = 0 if torch.cuda.is_available() else -1
        print(f"🚀 GPU: {'✅ MSI RTX 3050 ACTIVÉ!' if self.device == 0 else '❌ CPU seulement'}")
        print(f"   VRAM: {torch.cuda.get_device_properties(0).total_memory/1e9:.1f}GB" if self.device == 0 else "")
        
        # ✅ MODÈLE LLAMA RTX 3050
        print("🔄 Chargement Llama 3.2 RTX 3050...")
        LOCAL_MODEL_PATH = r"C:\Users\msi\models\Llama-3.2-1B-Instruct"
        if not os.path.exists(LOCAL_MODEL_PATH):
            print(f"❌ Modèle non trouvé: {LOCAL_MODEL_PATH}")
            self.tokenizer = self.model = None
            return

        try:
            self.tokenizer = AutoTokenizer.from_pretrained(LOCAL_MODEL_PATH, local_files_only=True)
            
            self.model = AutoModelForCausalLM.from_pretrained(
                LOCAL_MODEL_PATH,
                torch_dtype=torch.float16,
                device_map="auto" if self.device == 0 else "cpu",  # RTX 3050 AUTO !
                local_files_only=True,
                low_cpu_mem_usage=True,
                trust_remote_code=True
            )
            self.model.eval()
            print(f"✅ Llama 3.2 3B chargé ({'RTX 3050' if self.device == 0 else 'CPU'})")
            
        except Exception as e:
            print(f"❌ Erreur modèle: {e}")
            self.tokenizer = self.model = None

    def rechercher_contexte(self, question, k=1):  # RTX 3050: k=2
        if not self.vectorstore:
            return [], []
        try:
            docs = self.vectorstore.similarity_search(question, k=k)
            contextes = [doc.page_content[:400] for doc in docs]  # RTX 3050: 400 char
            sources = [doc.metadata['source'] for doc in docs]
            return contextes, sources
        except Exception as e:
            print(f"❌ Erreur recherche: {e}")
            return [], []

    def generer_reponse(self, question, contextes):
        if not self.tokenizer or not self.model:
            return "❌ Modèle non disponible"

        contexte_combine = "\n\n".join(contextes[:2])  # RTX 3050: 2 max
        
        prompt = f"""EXPsERT ISO 9001 + PROCÉDURES COMPEX

CONTEXTE: {contexte_combine}

QUESTION: {question}

RÉPONSE:"""

        try:
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=150
            )
            if self.device == 0:  # RTX 3050
                inputs = {k: v.to('cuda') for k, v in inputs.items()}


            print("⏳ Génération RTX 3050...")
            
            with torch.no_grad():
                output_ids = self.model.generate(
                    inputs["input_ids"],
                    attention_mask=inputs.get("attention_mask"),
                    max_new_tokens=256,  # RTX 3050: 128 tokens = 15s !
                    do_sample=True,
                    temperature=0.5,
                    top_p=0.9,
                    repetition_penalty=1.1,
                    pad_token_id=self.tokenizer.eos_token_id
                )

            reponse = self.tokenizer.decode(
                output_ids[0][inputs["input_ids"].shape[1]:],
                skip_special_tokens=True
            ).strip()

            return reponse.replace("RÉPONSE:", "").strip() or "Réponse basée sur ISO 9001."
            
        except Exception as e:
            return f"❌ Erreur: {e}"

    def poser_question(self, question):
        contextes, sources = self.rechercher_contexte(question)
        print(f"📚 Contextes trouvés: {len(contextes)}")
        
        reponse = self.generer_reponse(question, contextes)
        
        print(f"\n💡 Réponse:\n{reponse}")
        print(f"\n📁 Sources: {list(set(sources))}\n")
        return reponse, sources

def main():
    systeme = RAGLlamaRTX3050()
    
    print("="*70)
    print("🚀 CHATBOT ISO 9001 RTX 3050 MSI - 15s/réponse")
    print("="*70 + "\n")
    
    if not systeme.model:
        print("❌ Modèle non chargé")
        return
    
    while True:
        try:
            question = input("🎯 Question (quit): ").strip()
            if question.lower() == 'quit':
                print("\n👋 RTX 3050 OFF !")
                break
            if not question:
                continue
            systeme.poser_question(question)
        except KeyboardInterrupt:
            print("\n👋 Au revoir!")
            break

if __name__ == "__main__":
    main()