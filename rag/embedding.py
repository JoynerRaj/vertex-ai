"""
rag/embedding.py

Thin wrapper — delegates to ingestion.embedding so the whole codebase
uses a single, lazy-initialized Vertex AI embedding model.
"""
from ingestion.embedding import generate_embeddings, embed_query

def get_query_embedding(query: str):
    """Return the embedding vector for a single query string."""
    return embed_query(query)