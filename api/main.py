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

app.mount(
    "/static",
    StaticFiles(directory="frontend/static"),
    name="static"
)

app.include_router(router)

logger.info("Vertex AI RAG Chatbot started.")