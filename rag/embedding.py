from vertexai.language_models import TextEmbeddingModel

embedding_model = TextEmbeddingModel.from_pretrained(
    "text-embedding-005"
)

def get_query_embedding(query: str):

    embedding = embedding_model.get_embeddings([query])[0]

    return embedding.values