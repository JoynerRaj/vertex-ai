# Vertex AI RAG Chatbot

A **Retrieval-Augmented Generation (RAG)** chatbot powered by **Vertex AI Gemini**, **Vertex AI Embeddings**, and **Pinecone** vector database — served via a **FastAPI** backend.

## Project Structure

```
vertex-rag-chatbot/
├── api/                        # FastAPI application
│   ├── __init__.py
│   ├── main.py                 # App factory, logging, middleware
│   ├── routes.py               # API endpoints (/upload, /chat, /health)
│   └── schemas.py              # Pydantic request/response models
│
├── ingestion/                  # RAG ingestion pipeline
│   ├── __init__.py
│   ├── file_loader.py          # Load PDF, DOCX, TXT files
│   ├── chunking.py             # Split documents into chunks
│   ├── embedding.py            # Generate Vertex AI embeddings
│   ├── vectordb.py             # Store embeddings in Pinecone
│   └── retrieval.py            # Similarity search from Pinecone
│
├── frontend/                   # UI
│   ├── static/
│   │   ├── css/style.css
│   │   └── js/app.js
│   └── templates/
│       └── index.html
│
├── uploads/                    # Uploaded files (git-ignored)
├── documents/                  # Source documents (git-ignored)
├── logs/                       # Application logs (git-ignored)
│
├── config.py                   # Settings & credential setup
├── requirements.txt
└── .env                        # Environment variables (git-ignored)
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
```

### 3. Add Google credentials

Place your GCP service account JSON as `service_account.json` in the project root.  
The service account needs the **Vertex AI User** IAM role.

### 4. Run the server

```bash
uvicorn api.main:app --reload
```

Open **http://127.0.0.1:8000** in your browser.

## API Endpoints

| Method | Endpoint  | Description                          |
|--------|-----------|--------------------------------------|
| GET    | `/`       | Serve the chat UI                    |
| GET    | `/health` | Health check                         |
| POST   | `/upload` | Upload & index a document (PDF/DOCX/TXT) |
| POST   | `/chat`   | Ask a question against indexed docs  |

## RAG Pipeline

```
Upload → file_loader → chunking → embedding (Vertex AI) → Pinecone
Query  → embed query → Pinecone similarity search → Gemini → response
```
