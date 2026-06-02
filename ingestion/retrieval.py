import warnings
warnings.filterwarnings("ignore")

import vertexai  # pyrefly: ignore [missing-import]
from pinecone import Pinecone  # pyrefly: ignore [missing-import]
from langchain_google_vertexai import VertexAIEmbeddings  # pyrefly: ignore [missing-import]
from config import env, setup_google_credentials

_embedding_model = None
_index = None


def _get_clients():
    global _embedding_model, _index
    if _embedding_model is None:
        setup_google_credentials()
        vertexai.init(
            project=env.PROJECT_ID,
            location=env.LOCATION
        )
        _embedding_model = VertexAIEmbeddings(model_name="text-embedding-005")

    if _index is None:
        pc = Pinecone(api_key=env.PINECONE_API_KEY)
        _index = pc.Index(env.PINECONE_INDEX_NAME)

    return _embedding_model, _index


def retrieve_documents(query, top_k=3):
    """
    Retrieve similar documents from Pinecone.

    Parameters:
    ----------
    query : str
        User question/query

    top_k : int
        Number of results to retrieve
    """
    embedding_model, index = _get_clients()

    print(f"\nUser Query: {query}")

    query_embedding = embedding_model.embed_query(query)
    print("Query embedding generated")

    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True
    )
    print(f"Top {top_k} results retrieved\n")

    retrieved_chunks = []
    for match in results["matches"]:
        retrieved_chunks.append({
            "score": match["score"],
            "text": match["metadata"]["text"]
        })

    return retrieved_chunks


if __name__ == "__main__":
    query = "What is machine learning?"
    results = retrieve_documents(query)

    print("=" * 60)
    for i, result in enumerate(results, start=1):
        print(f"\nResult {i}")
        print(f"Similarity Score: {result['score']}")
        print("\nRetrieved Text:")
        print(result["text"])
        print("-" * 60)