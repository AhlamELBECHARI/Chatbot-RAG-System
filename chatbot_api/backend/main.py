# ✅ IMPORTER Document EN PREMIER
from docx import Document

import io
import os
from typing import List
from openpyxl import load_workbook
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import uvicorn
from rag_system import ISO_RAG_System

app = FastAPI(title="ISO 9001 RAG Chatbot - Chroma + LLaMA Vestale")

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

chatbot: ISO_RAG_System | None = None

@app.on_event("startup")
async def startup():
    global chatbot
    chatbot = ISO_RAG_System()
    print("✅ Chatbot Chroma+LLaMA Vestale prêt")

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

# ✅ ENDPOINT /chat (simple)
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if chatbot is None:
        return ChatResponse(response="❌ Chatbot non initialisé.")

    try:
        reponse = chatbot.get_answer(request.question, k=request.k)
        return ChatResponse(response=reponse)
    except Exception as e:
        return ChatResponse(response=f"❌ Erreur: {e}")

# ✅ ENDPOINT /chat/stream (AJOUTÉ)
@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """Streaming en temps réel"""
    if chatbot is None:
        async def error_gen():
            yield "data: ❌ Chatbot non initialisé.\n\n"
        return StreamingResponse(error_gen(), media_type="text/event-stream")
    
    async def stream_generator():
        try:
            # Récupérer les documents pertinents
            relevant_docs = chatbot.get_relevant_documents(request.question, k=request.k)
            context = chatbot.format_context(relevant_docs)
            
            # Créer le prompt
            prompt_input = chatbot.prompt_template.format(
                context=context,
                question=request.question
            )
            
            # Invoquer le LLM Groq avec streaming
            response = chatbot.client.chat.completions.create(
                model=chatbot.model,
                messages=[
                    {"role": "system", "content": "Tu es un expert ISO 9001. Réponds en français uniquement."},
                    {"role": "user", "content": prompt_input}
                ],
                temperature=0.3,
                max_completion_tokens=2048,
                top_p=0.9,
                stream=True,
            )
            
            # Streaming des chunks
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield f"data: {chunk.choices[0].delta.content}\n\n"
            
            yield "data: [DONE]\n\n"
                    
        except Exception as e:
            yield f"data: ❌ Erreur: {str(e)}\n\n"
    
    return StreamingResponse(stream_generator(), media_type="text/event-stream")

# ✅ ENDPOINT /models (AJOUTÉ)
@app.get("/models")
async def get_models():
    """Récupérer les modèles disponibles"""
    return {
        "models": ["llama-3.3-70b-versatile"],
        "current": "llama-3.3-70b-versatile"
    }

# main.py - MODIFIEZ L'ENDPOINT /analyze

@app.post("/analyze")
async def analyze_file(file: UploadFile = File(...)):
    """Analyser un document pour conformité ISO 9001"""
    if chatbot is None:
        return {"success": False, "results": [], "message": "Chatbot non initialisé"}

    try:
        content_bytes = await file.read()
        ext = os.path.splitext(file.filename)[1].lower()

        # ---- Lecture du fichier (même code) ----
        if ext in [".txt", ".md"]:
            text = content_bytes.decode("utf-8", errors="ignore")
        elif ext in [".docx"]:
            doc = Document(io.BytesIO(content_bytes))
            paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
            text = "\n\n".join(paragraphs)
        elif ext in [".xlsx", ".xlsm"]:
            wb = load_workbook(io.BytesIO(content_bytes), data_only=True)
            text_parts = []
            for sheet in wb.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    cells = [str(c) for c in row if c is not None]
                    if cells:
                        text_parts.append(" | ".join(cells))
            text = "\n".join(text_parts)
        else:
            return {
                "success": False,
                "results": [],
                "message": f"Format non supporté: {ext}"
            }

        # Découper en sections SIGNIFICATIVES (plus intelligemment)
        sections = []
        paragraphs = text.split('\n\n')
        current_section = ""
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
                
            # Si le paragraphe est long, le traiter seul
            if len(para.split()) > 50:
                if current_section:
                    sections.append(current_section)
                    current_section = ""
                sections.append(para)
            # Sinon, regrouper avec les précédents
            else:
                if len(current_section.split()) + len(para.split()) > 150:
                    sections.append(current_section)
                    current_section = para
                else:
                    if current_section:
                        current_section += "\n\n" + para
                    else:
                        current_section = para
        
        if current_section:
            sections.append(current_section)
        
        # Filtrer les sections trop courtes
        sections = [s for s in sections if len(s.strip()) > 50]
        
        if not sections:
            return {
                "success": False,
                "results": [],
                "message": "Document vide ou non parsable"
            }

        results: List[ComplianceResult] = []

        # ✅ ANALYSE PAR SECTION AVEC LA NOUVELLE MÉTHODE
        for section in sections[:15]:  # Limiter à 15 sections max
            if len(section.strip()) < 20:
                continue
                
            # Utiliser la nouvelle méthode d'analyse
            analysis = chatbot.analyze_compliance(section, k=3)
            
            # Créer l'objet ComplianceResult
            result = ComplianceResult(
                exigence_iso=analysis.get("EXIGENCE", "Non déterminé"),
                resume_exigence=analysis.get("RESUME", "N/A"),
                conformite=analysis.get("CONFORMITE", "Non évalué"),
                justification=analysis.get("JUSTIFICATION", "N/A"),
                actions_correctives=analysis.get("ACTIONS", "Aucune action"),
            )
            
            # Filtrer les résultats non pertinents
            if result.exigence_iso != "Non déterminé" and result.conformite != "Non évalué":
                results.append(result)

        # Calculer le taux de conformité uniquement sur les résultats pertinents
        if results:
            conformites_positives = sum(1 for r in results if r.conformite == "Oui")
            taux_conformite = int((conformites_positives / len(results)) * 100)
        else:
            taux_conformite = 0

        # ✅ Retourner la structure formatée
        return {
            "success": True,
            "filename": file.filename,
            "sections_analyzed": len(sections),
            "taux_conformite": taux_conformite,
            "exigences_analysees": len(results),
            "resultats": [
                {
                    "exigence": r.exigence_iso,
                    "resume": r.resume_exigence,
                    "conformite": r.conformite,
                    "justification": r.justification,
                    "actions_correctives": r.actions_correctives,
                }
                for r in results
            ]
        }

    except Exception as e:
        return {
            "success": False,
            "results": [],
            "message": f"Erreur lors de l'analyse: {str(e)}"
        }


# ✅ ENDPOINT /health
@app.get("/health")
async def health():
    return {
        "status": "ok",
        "rag_ready": chatbot is not None,
        "model": "llama-3.3-70b-versatile"
    }

# ✅ ROOT endpoint (pour déboguer)
@app.get("/")
async def root():
    return {
        "name": "ISO 9001 RAG Chatbot",
        "endpoints": {
            "chat": "/chat (POST)",
            "chat_stream": "/chat/stream (POST)",
            "analyze": "/analyze (POST)",
            "models": "/models (GET)",
            "health": "/health (GET)"
        }
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
