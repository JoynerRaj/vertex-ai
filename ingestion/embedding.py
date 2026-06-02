import os
import warnings
from langchain_core._api import LangChainDeprecationWarning
warnings.simplefilter("ignore", category=LangChainDeprecationWarning)

import vertexai  # pyrefly: ignore [missing-import]
from langchain_google_vertexai import VertexAIEmbeddings  # pyrefly: ignore [missing-import]
from config import env, setup_google_credentials

_embedding_model = None


def _get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        setup_google_credentials()
        vertexai.init(
            project=env.PROJECT_ID,
            location=env.LOCATION
        )
        _embedding_model = VertexAIEmbeddings(model_name="text-embedding-005")
    return _embedding_model


def generate_embeddings(chunks):
    model = _get_embedding_model()
    texts = [chunk.page_content for chunk in chunks]
    embeddings = model.embed_documents(texts)
    return embeddings


def embed_query(text: str):
    model = _get_embedding_model()
    return model.embed_query(text)