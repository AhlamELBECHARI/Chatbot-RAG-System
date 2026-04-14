from docx import Document


import io
import os
from typing import List

from openpyxl import load_workbook
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from chatbot_ollama import ChromaDBChatbot




app = FastAPI(title="ISO 9001 RAG Chatbot - Chroma + Ollama")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "file://",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

chatbot: ChromaDBChatbot | None = None


@app.on_event("startup")
async def startup():
    global chatbot
    chatbot = ChromaDBChatbot()  # utilise ton chroma_db_clean_v2
    print("✅ Chatbot Chroma+Ollama prêt")


class ChatRequest(BaseModel):
    question: str
    k: int = 5


class ChatResponse(BaseModel):
    response: str


class ComplianceResult(BaseModel):
    exigence_iso: str
    resume_exigence: str
    conformite: str
    justification: str
    actions_correctives: str



@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if chatbot is None:
        return ChatResponse(response="❌ Chatbot non initialisé.")

    try:
        reponse = chatbot.get_answer(request.question, k=request.k)
        return ChatResponse(response=reponse)
    except Exception as e:
        return ChatResponse(response=f"❌ Erreur: {e}")


@app.post("/analyze", response_model=List[ComplianceResult])
async def analyze_file(file: UploadFile = File(...)):
    if chatbot is None:
        return []

    # lire le fichier brut
    content_bytes = await file.read()

    # détecter l'extension
    ext = os.path.splitext(file.filename)[1].lower()

    # ---- 1) Fichiers texte simples ----
    if ext in [".txt", ".md"]:
        text = content_bytes.decode("utf-8", errors="ignore")

    # ---- 2) Fichiers Word (.docx) ----
    elif ext in [".docx"]:
        doc = Document(io.BytesIO(content_bytes))
        paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        text = "\n\n".join(paragraphs)

    # ---- 3) Fichiers Excel (.xlsx, .xlsm) ----
    elif ext in [".xlsx", ".xlsm"]:
        wb = load_workbook(io.BytesIO(content_bytes), data_only=True)
        text_parts = []
        for sheet in wb.worksheets:
            for row in sheet.iter_rows(values_only=True):
                cells = [str(c) for c in row if c is not None]
                if cells:
                    text_parts.append(" | ".join(cells))
        text = "\n".join(text_parts)

    # ---- 4) Autres formats non supportés ----
    else:
        return []


    # découper en sections (paragraphe simple)
    sections = [p.strip() for p in text.split("\n\n") if p.strip()]

    results: List[ComplianceResult] = []

    for section in sections:
        # 1) Récupérer le contexte ISO
        docs = chatbot.get_relevant_documents(section, k=2)
        ctx = chatbot.format_context(docs)

        # 2) Prompt spécial analyse de conformité
        question = f"""
    TEXTE À ANALYSER :
    {section}

    À partir de ce texte et du contexte ISO 9001, remplis les champs suivants :

    EXIGENCE: (référence ISO 9001 approximative, ex. "ISO 9001:2015 - § 7.2 a)")
    RESUME: (1–2 phrases qui résument l'exigence)
    CONFORMITE: (Oui / Non / Partiel)
    JUSTIFICATION: (3–5 phrases)
    ACTIONS: (2–4 actions correctives recommandées)

    Réponds STRICTEMENT dans ce format :

    EXIGENCE:
    ...
    RESUME:
    ...
    CONFORMITE:
    ...
    JUSTIFICATION:
    ...
    ACTIONS:
    ...
    """

        # 3) Appel au LLM
        reponse = chatbot.llm.invoke(
            chatbot.prompt_template.format(
                context=ctx,
                question=question,
            )
        )
        txt = chatbot.output_parser.parse(reponse.content)

        # 4) Petit parseur pour extraire les champs
        def extract(field: str) -> str:
            marker = field + ":"
            parts = txt.split(marker, 1)
            if len(parts) < 2:
                return ""
            rest = parts[1]
            for other in ["EXIGENCE:", "RESUME:", "CONFORMITE:", "JUSTIFICATION:", "ACTIONS:"]:
                if other != marker and other in rest:
                    rest = rest.split(other, 1)[0]
            return rest.strip()

        exigence_iso = extract("EXIGENCE")
        resume_exigence = extract("RESUME")
        conformite = extract("CONFORMITE")
        justification = extract("JUSTIFICATION")
        actions_correctives = extract("ACTIONS")

        # 5) Remplir l'objet Pydantic
        results.append(
            ComplianceResult(
                exigence_iso=exigence_iso,
                resume_exigence=resume_exigence,
                conformite=conformite,
                justification=justification,
                actions_correctives=actions_correctives,
            )
        )

    return results



@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run("main_chroma:app", host="0.0.0.0", port=8000, reload=True)