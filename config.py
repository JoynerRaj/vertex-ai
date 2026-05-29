from dotenv import load_dotenv
import os

load_dotenv()

PROJECT_ID = os.getenv("PROJECT_ID")
LOCATION = os.getenv("LOCATION")

INDEX_ENDPOINT_ID = os.getenv("INDEX_ENDPOINT_ID")
DEPLOYED_INDEX_ID = os.getenv("DEPLOYED_INDEX_ID")

GEMINI_MODEL = os.getenv("GEMINI_MODEL")

TEMPERATURE = float(os.getenv("TEMPERATURE"))

MAX_OUTPUT_TOKENS = int(
    os.getenv("MAX_OUTPUT_TOKENS")
)

TOP_K_RESULTS = int(
    os.getenv("TOP_K_RESULTS")
)