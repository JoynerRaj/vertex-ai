import logging
import logging.handlers
import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from api.routes import router


# ─── Logging Setup ────────────────────────────────────────────────────────────

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/app.log", encoding="utf-8")
    ]
)

logger = logging.getLogger(__name__)


# ─── App Initialization ───────────────────────────────────────────────────────

app = FastAPI(
    title="Vertex AI RAG Chatbot",
    description="A Retrieval-Augmented Generation chatbot powered by Vertex AI Gemini and Pinecone.",
    version="1.0.0"
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app.mount(
    "/static",
    StaticFiles(directory=os.path.join(BASE_DIR, "frontend", "static")),
    name="static"
)

app.include_router(router)

from fastapi.responses import PlainTextResponse
from fastapi import Request
import traceback

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    error_msg = f"Exception: {str(exc)}\n\nTraceback:\n{traceback.format_exc()}"
    logger.error(error_msg)
    return PlainTextResponse(error_msg, status_code=500)

logger.info("Vertex AI RAG Chatbot started.")