import shutil
import logging

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.requests import Request
from fastapi.templating import Jinja2Templates

from api.schemas import ChatRequest, ChatResponse, UploadResponse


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


        return ChatResponse(
            response="[Integration pending] Member 2's RAG module will be connected here."
        )

    except Exception as e:
        logger.error(f"Error in /chat: {e}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")
