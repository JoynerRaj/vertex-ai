import os
from dotenv import load_dotenv

load_dotenv(override=True)

class Settings:
    GEMINI_API_KEY=os.getenv("GEMINI_API_KEY")

    # Vertex AI
    PROJECT_ID = os.getenv("PROJECT_ID")
    LOCATION = os.getenv("LOCATION")

    # Pinecone
    PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
    PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")
    
env = Settings()