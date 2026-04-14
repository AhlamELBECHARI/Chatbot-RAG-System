# main.py - API FastAPI ISO Assistant
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from rag_llama_rtx3050 import RAGLlamaRTX3050


app = FastAPI(title="ISO 9001 RAG Chatbot")

# CORS pour ton frontend (localhost)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "file://",  # si tu ouvres index.html directement
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag_system: RAGLlamaRTX3050 | None = None


@app.on_event("startup")
async def startup():
    global rag_system
    print("🔄 Initialisation du système RAG...")
    # chemin absolu pour la base FAISS
    vector_db_path = r"C:\Users\msi\Downloads\iso_chatbot\iso_vector_db"
    rag_system = RAGLlamaRTX3050(vector_db_path=vector_db_path)
    print("✅ Système RAG prêt")


class ChatRequest(BaseModel):
    question: str
    k: int = 2


class ChatResponse(BaseModel):
    response: str
    sources: list[str]


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if rag_system is None:
        return ChatResponse(response="❌ Système RAG non initialisé.", sources=[])

    try:
        contextes, sources = rag_system.rechercher_contexte(
            request.question, k=request.k
        )
        reponse = rag_system.generer_reponse(request.question, contextes)

        return ChatResponse(
            response=reponse,
            sources=list(set(sources)),
        )
    except Exception as e:
        return ChatResponse(
            response=f"❌ Erreur: {str(e)}",
            sources=[],
        )


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
