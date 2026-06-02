import warnings

# Suppress warnings
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore")

# Import modules
from ingestion.file_loader import load_document
from ingestion.chunking import chunk_documents
from ingestion.embedding import generate_embeddings
from ingestion.upload_index import create_jsonl

# NEW IMPORTS
from ingestion.vectordb import store_embeddings
from ingestion.retrieval import retrieve_documents


# =========================================================
# STEP 1 — LOAD DOCUMENT
# =========================================================

documents = load_document(
    "documents/Artificial intelligence.pdf"
)

print(f"\nLoaded {len(documents)} pages")


# =========================================================
# STEP 2 — CHUNK DOCUMENT
# =========================================================

chunks = chunk_documents(documents)

print(f"Created {len(chunks)} chunks")


# =========================================================
# STEP 3 — GENERATE EMBEDDINGS
# =========================================================

embeddings = generate_embeddings(chunks)

print("Embeddings generated")


# =========================================================
# STEP 4 — CREATE JSONL FILE
# =========================================================

create_jsonl(chunks, embeddings)

print("JSONL file created")


# =========================================================
# STEP 5 — STORE IN PINECONE
# =========================================================

# Extract text from chunks
chunk_texts = [chunk.page_content for chunk in chunks]

# Store vectors in Pinecone
store_embeddings(chunk_texts, embeddings)

print("Vectors stored in Pinecone")


# =========================================================
# STEP 6 — TEST RETRIEVAL
# =========================================================

query = "What is Artificial Intelligence?"

results = retrieve_documents(
    query=query,
    top_k=3
)

print("\n" + "=" * 70)
print("RETRIEVAL RESULTS")
print("=" * 70)

for i, result in enumerate(results, start=1):

    print(f"\nResult {i}")

    print(f"\nSimilarity Score: {result['score']}")

    print("\nRetrieved Text:\n")

    print(result["text"])

    print("\n" + "-" * 70)


print("\nPipeline completed successfully")