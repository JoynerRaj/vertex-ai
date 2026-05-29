import warnings
warnings.filterwarnings("ignore")

# pyrefly: ignore [missing-import]
import vertexai
# pyrefly: ignore [missing-import]
from pinecone import Pinecone
# pyrefly: ignore [missing-import]
from langchain_google_vertexai import VertexAIEmbeddings

from config import env


# Initialize Vertex AI
vertexai.init(
    project=env.PROJECT_ID,
    location=env.LOCATION
)

# Initialize Embedding Model
embedding_model = VertexAIEmbeddings(
    model_name="text-embedding-005"
)

# Initialize Pinecone
pc = Pinecone(api_key=env.PINECONE_API_KEY)

# Connect to Pinecone Index
index = pc.Index(env.PINECONE_INDEX_NAME)


def retrieve_documents(query, top_k=3):
    """
    Retrieve similar documents from Pinecone

    Parameters:
    ----------
    query : str
        User question/query

    top_k : int
        Number of results to retrieve
    """

    print(f"\nUser Query: {query}")

    # Convert query into embedding
    query_embedding = embedding_model.embed_query(query)

    print("Query embedding generated")

    # Search Pinecone
    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True
    )

    print(f"Top {top_k} results retrieved\n")

    retrieved_chunks = []

    # Extract retrieved text
    for match in results["matches"]:

        score = match["score"]

        text = match["metadata"]["text"]

        retrieved_chunks.append({
            "score": score,
            "text": text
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