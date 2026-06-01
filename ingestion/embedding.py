import os
import warnings
from langchain_core._api import LangChainDeprecationWarning
warnings.simplefilter("ignore", category=LangChainDeprecationWarning)

from dotenv import load_dotenv
# pyrefly: ignore [missing-import]
import vertexai
# pyrefly: ignore [missing-import]
from langchain_google_vertexai import VertexAIEmbeddings
from config import env

# Initialize Vertex AI
vertexai.init(
project=env.PROJECT_ID,
location=env.LOCATION
)
# Create embedding model
embedding_model = VertexAIEmbeddings(
model_name="text-embedding-005"
)
# Generate embeddings
def generate_embeddings(chunks):
    texts = [chunk.page_content for chunk in chunks]
    embeddings = embedding_model.embed_documents(texts)
    return embeddings