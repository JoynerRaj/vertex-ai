import os
from dotenv import load_dotenv

load_dotenv(override=True)


class Settings:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    # Vertex AI
    PROJECT_ID = os.getenv("PROJECT_ID")
    LOCATION = os.getenv("LOCATION", "us-central1")

    # Pinecone
    PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
    PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")

    # Google credentials (service account JSON path)
    GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

    # Gemini model config (from rag module)
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))
    MAX_OUTPUT_TOKENS = int(os.getenv("MAX_OUTPUT_TOKENS", "1024"))
    TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "3"))


env = Settings()


def setup_google_credentials():
    """
    Set GOOGLE_APPLICATION_CREDENTIALS in the OS environment if configured in .env.
    Call this before initializing any Vertex AI / Google Cloud clients.
    """
    if env.GOOGLE_APPLICATION_CREDENTIALS:
        cred_path = os.path.abspath(env.GOOGLE_APPLICATION_CREDENTIALS)
        if not os.path.exists(cred_path):
            raise FileNotFoundError(
                f"Service account file not found: {cred_path}\n"
                "Place your service_account.json in the project root and set "
                "GOOGLE_APPLICATION_CREDENTIALS=service_account.json in .env"
            )
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = cred_path
