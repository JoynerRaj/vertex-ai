from dotenv import load_dotenv
# pyrefly: ignore [missing-import]
from pinecone import Pinecone, ServerlessSpec
from config import env

# Initialize Pinecone
pc = Pinecone(api_key=env.PINECONE_API_KEY)

# Check if index exists
existing_indexes = [index.name for index in pc.list_indexes()]

if env.PINECONE_INDEX_NAME not in existing_indexes:
    pc.create_index(
        name=env.PINECONE_INDEX_NAME,
        dimension=768,      # Vertex AI embedding dimension
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1"
        )
    )
    print(f"Index '{env.PINECONE_INDEX_NAME}' created successfully")

else:
    print(f"Index '{env.PINECONE_INDEX_NAME}' already exists")

# Connect to index
index = pc.Index(env.PINECONE_INDEX_NAME)


def store_embeddings(chunks, embeddings):
    """
    Store embeddings and metadata in Pinecone

    Parameters:
    ----------
    chunks : list
        List of chunk texts

    embeddings : list
        List of embedding vectors
    """

    vectors = []

    import uuid
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):

        vector_data = {
            "id": str(uuid.uuid4()),
            "values": embedding,
            "metadata": {
                "text": chunk.page_content
            }
        }

        vectors.append(vector_data)

    # Upload vectors to Pinecone
    index.upsert(vectors=vectors)

    print(f"{len(vectors)} vectors stored in Pinecone")


def similarity_search(query_embedding, top_k=3):
    """
    Perform similarity search in Pinecone

    Parameters:
    ----------
    query_embedding : list
        Embedding vector of user query

    top_k : int
        Number of similar chunks to retrieve
    """

    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True
    )

    return results