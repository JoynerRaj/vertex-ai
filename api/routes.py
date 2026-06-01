import uuid
import shutil
import logging
import os

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.requests import Request
from fastapi.templating import Jinja2Templates

from api.schemas import ChatRequest, ChatResponse, UploadResponse

from ingestion.file_loader import load_pdf, load_docx
from ingestion.chunking import chunk_documents
from ingestion.embedding import generate_embeddings
from ingestion.vectordb import store_embeddings

from ingestion.retrieval import retrieve_documents
from rag.generator import generate_answer
# ─────────────────────────────────────────────────────────────────────────────


logger = logging.getLogger(__name__)

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "frontend", "templates"))

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


# ─── Home ─────────────────────────────────────────────────────────────────────

@router.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


# ─── Health Check ─────────────────────────────────────────────────────────────

@router.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "Vertex AI RAG Chatbot"
    }


# ─── Upload ───────────────────────────────────────────────────────────────────

@router.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    try:
        filename = file.filename
        ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type '{ext}'. Allowed: PDF, DOCX, TXT"
            )

        logger.info(f"Upload started: {filename}")

        # Step 1 — Save file to disk
        file_path = os.path.join(UPLOADS_DIR, filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # ─────────────────────────────────────────────────────────────────────
        # Load document
        if ext == ".pdf":
            docs = load_pdf(file_path)
        elif ext == ".docx":
            docs = load_docx(file_path)

        # Chunk it
        chunks = chunk_documents(docs)

        # Embed and store
        embeddings = generate_embeddings(chunks)
        store_embeddings(chunks, embeddings)

        # ─────────────────────────────────────────────────────────────────────

        logger.info(f"File saved: {filename}")

        return UploadResponse(
            message=f"{filename} uploaded successfully",
            filename=filename
        )

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"Error in /upload: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


# ─── Chat ─────────────────────────────────────────────────────────────────────

@router.post("/chat", response_model=ChatResponse)
async def chat(data: ChatRequest):
    try:
        logger.info(f"Chat query received: {data.query}")

        # ─────────────────────────────────────────────────────────────────────
        # RAG Pipeline Execution
        retrieved_docs = retrieve_documents(data.query)
        
        if not retrieved_docs:
            return ChatResponse(
                response="No relevant information found in the uploaded documents."
            )
            
        context = "\n\n".join([doc["text"] for doc in retrieved_docs])
        answer = generate_answer(data.query, context)
        
        return ChatResponse(response=answer)
        # ─────────────────────────────────────────────────────────────────────

    except Exception as e:
        logger.error(f"Error in /chat: {e}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")
