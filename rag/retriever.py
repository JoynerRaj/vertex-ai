"""
rag/retriever.py

Thin wrapper — delegates to ingestion.retrieval which uses Pinecone
for similarity search. Replaces the old Vertex AI Matching Engine approach.
"""
from ingestion.retrieval import retrieve_documents


def retrieve_docs(query: str, top_k: int = 3):
    """
    Retrieve the most relevant document chunks for a query.

    Returns a list of dicts with keys: 'score', 'text'.
    """
    return retrieve_documents(query, top_k=top_k)