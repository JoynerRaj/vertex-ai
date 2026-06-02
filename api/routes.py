import shutil
import logging

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.requests import Request
from fastapi.templating import Jinja2Templates

from api.schemas import ChatRequest, ChatResponse, UploadResponse

# ─── Ingestion pipeline imports ───────────────────────────────────────────────
from ingestion.file_loader import load_document
from ingestion.chunking import chunk_documents
from ingestion.embedding import generate_embeddings, embedding_model
from ingestion.vectordb import store_embeddings
from ingestion.retrieval import retrieve_documents

# ─── Gemini ───────────────────────────────────────────────────────────────────
import google.generativeai as genai
from config import env

genai.configure(api_key=env.GEMINI_API_KEY)
gemini = genai.GenerativeModel("gemini-1.5-flash")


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

        # Step 1 — Retrieve relevant chunks from Pinecone
        retrieved = retrieve_documents(data.query, top_k=3)

        if not retrieved:
            return ChatResponse(response="I couldn't find any relevant information for your query.")

        # Step 2 — Build context string from retrieved chunks
        context = "\n\n".join(
            f"[Chunk {i+1} | score: {r['score']:.3f}]\n{r['text']}"
            for i, r in enumerate(retrieved)
        )

        # Step 3 — Build prompt and call Gemini
        prompt = (
            "You are a helpful assistant. Answer the user's question based strictly on "
            "the context below. If the answer is not in the context, say so.\n\n"
            f"Context:\n{context}\n\n"
            f"Question: {data.query}\n\n"
            "Answer:"
        )

        gemini_response = gemini.generate_content(prompt)
        answer = gemini_response.text.strip()

        logger.info("Gemini response generated successfully")

        return ChatResponse(response=answer)

    except Exception as e:
        logger.error(f"Error in /chat: {e}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")
