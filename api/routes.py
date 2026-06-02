import shutil
import logging

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.requests import Request
from fastapi.templating import Jinja2Templates

from api.schemas import ChatRequest, ChatResponse, UploadResponse

# ─── Ingestion pipeline ───────────────────────────────────────────────────────
from ingestion.file_loader import load_document
from ingestion.chunking import chunk_documents
from ingestion.embedding import generate_embeddings
from ingestion.vectordb import store_embeddings

# ─── RAG pipeline (retrieve → prompt → generate → memory) ────────────────────
from rag.query_cleaner import clean_query
from rag.response_generator import generate_response


logger = logging.getLogger(__name__)

router = APIRouter()

templates = Jinja2Templates(directory="frontend/templates")

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


# ─── Home ─────────────────────────────────────────────────────────────────────

@router.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request}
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
        file_path = f"uploads/{filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(f"File saved: {filename}")

        # Step 2 — Load document
        documents = load_document(file_path)
        logger.info(f"Loaded {len(documents)} page(s) from {filename}")

        # Step 3 — Chunk
        chunks = chunk_documents(documents)
        logger.info(f"Created {len(chunks)} chunks from {filename}")

        # Step 4 — Generate embeddings
        embeddings = generate_embeddings(chunks)
        logger.info(f"Generated {len(embeddings)} embeddings")

        # Step 5 — Store in Pinecone
        chunk_texts = [chunk.page_content for chunk in chunks]
        store_embeddings(chunk_texts, embeddings)
        logger.info(f"Stored {len(embeddings)} vectors in Pinecone")

        return UploadResponse(
            message=f"{filename} uploaded and indexed successfully ({len(chunks)} chunks)",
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

        # Step 1 — Clean/normalize the query
        cleaned = clean_query(data.query)

        # Step 2 — Full RAG pipeline (retrieve → prompt → Gemini → memory)
        result = generate_response(cleaned)

        if not result["sources"]:
            return ChatResponse(
                response="I couldn't find any relevant information for your query."
            )

        logger.info("Response generated successfully")

        return ChatResponse(response=result["answer"])

    except Exception as e:
        logger.error(f"Error in /chat: {e}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")
