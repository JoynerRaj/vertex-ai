# Vertex AI RAG Chatbot

A **Retrieval-Augmented Generation (RAG)** chatbot powered by **Vertex AI Embeddings**, **Gemini 2.5 Flash**, and **Pinecone** vector database — served via a **FastAPI** backend.

## Project Structure

```
vertex-rag-chatbot/
├── api/                        # FastAPI application
│   ├── __init__.py
│   ├── main.py                 # App factory, logging, static files
│   ├── routes.py               # Endpoints: GET /, GET /health, POST /upload, POST /chat
│   └── schemas.py              # Pydantic request/response models
│
├── ingestion/                  # Document ingestion pipeline
│   ├── __init__.py
│   ├── file_loader.py          # Load PDF, DOCX, TXT files
│   ├── chunking.py             # Split documents into chunks
│   ├── embedding.py            # Vertex AI text-embedding-005 (lazy init)
│   ├── vectordb.py             # Store embeddings in Pinecone (lazy init)
│   └── retrieval.py            # Pinecone similarity search (lazy init)
│
├── rag/                        # RAG query pipeline
│   ├── __init__.py
│   ├── query_cleaner.py        # Normalize/clean user queries
│   ├── retriever.py            # Wrapper over ingestion.retrieval
│   ├── embedding.py            # Wrapper over ingestion.embedding
│   ├── prompt_builder.py       # Build prompt with history + context
│   ├── memory.py               # In-memory chat history (last 5 turns)
│   └── response_generator.py  # Orchestrate retrieve → prompt → Gemini → memory
│
├── frontend/                   # Web UI
│   ├── static/
│   │   ├── css/style.css
│   │   └── js/app.js
│   └── templates/
│       └── index.html
│
├── uploads/                    # Uploaded files at runtime (git-ignored)
├── documents/                  # Source documents (git-ignored)
├── logs/                       # Application logs (git-ignored)
│
├── config.py                   # Settings class + setup_google_credentials()
├── requirements.txt
├── README.md
└── .env                        # Secret keys — never commit (git-ignored)
```

## Setup

### 1. Clone & install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment

Create a `.env` file in the project root:

```env
GOOGLE_APPLICATION_CREDENTIALS=service_account.json
PROJECT_ID=your-gcp-project-id
LOCATION=asia-south1

PINECONE_API_KEY=your-pinecone-api-key
PINECONE_INDEX_NAME=rag-index

GEMINI_API_KEY=your-gemini-api-key

# Optional overrides (defaults shown)
GEMINI_MODEL=gemini-2.5-flash-preview-05-20
TEMPERATURE=0.2
MAX_OUTPUT_TOKENS=1024
TOP_K_RESULTS=3
```

### 3. Add Google credentials

Place your GCP service account JSON as `service_account.json` in the project root.  
The service account needs the **Vertex AI User** IAM role.

> ⚠️ `service_account.json` and `.env` are git-ignored and will **never** be committed.

### 4. Run the server

```bash
uvicorn api.main:app --reload
```

Open **http://127.0.0.1:8000** in your browser.

## API Endpoints

| Method | Endpoint   | Description                               |
|--------|------------|-------------------------------------------|
| GET    | `/`        | Serve the chat UI                         |
| GET    | `/health`  | Health check                              |
| POST   | `/upload`  | Upload & index a document (PDF/DOCX/TXT)  |
| POST   | `/chat`    | Ask a question against indexed documents  |

## RAG Pipeline

```
Upload:  file → load → chunk → embed (Vertex AI) → store (Pinecone)

Query:   user input → clean_query → retrieve (Pinecone)
                   → build_prompt (context + chat history)
                   → Gemini 2.5 Flash → save to memory → response
```
