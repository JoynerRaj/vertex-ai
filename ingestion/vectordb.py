from pinecone import Pinecone, ServerlessSpec  # pyrefly: ignore [missing-import]
from config import env

_pc = None
_index = None


def _get_index():
    global _pc, _index
    if _index is None:
        _pc = Pinecone(api_key=env.PINECONE_API_KEY)

        existing_indexes = [idx.name for idx in _pc.list_indexes()]

        if env.PINECONE_INDEX_NAME not in existing_indexes:
            _pc.create_index(
                name=env.PINECONE_INDEX_NAME,
                dimension=768,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region="us-east-1"
                )
            )
            print(f"Index '{env.PINECONE_INDEX_NAME}' created successfully")
        else:
            print(f"Index '{env.PINECONE_INDEX_NAME}' already exists")

        _index = _pc.Index(env.PINECONE_INDEX_NAME)
    return _index


def store_embeddings(chunks, embeddings):
    """
    Store embeddings and metadata in Pinecone.

    Parameters:
    ----------
    chunks : list
        List of chunk texts (strings)

    embeddings : list
        List of embedding vectors
    """
    index = _get_index()

    vectors = []
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        vectors.append({
            "id": f"chunk-{i}",
            "values": embedding,
            "metadata": {"text": chunk}
        })

    index.upsert(vectors=vectors)
    print(f"{len(vectors)} vectors stored in Pinecone")


def similarity_search(query_embedding, top_k=3):
    """
    Perform similarity search in Pinecone.

    Parameters:
    ----------
    query_embedding : list
        Embedding vector of user query

    top_k : int
        Number of similar chunks to retrieve
    """
    index = _get_index()
    return index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True
    )