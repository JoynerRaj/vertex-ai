import json
import uuid

# Convert chunks + embeddings into JSONL
def create_jsonl(chunks, embeddings, output_file="vectors.json"):
    with open(output_file, "w") as file:
        for chunk, embedding in zip(chunks, embeddings):
            record = {
                "id": str(uuid.uuid4()),
                "embedding": embedding,
                "metadata": {
                    "text": chunk.page_content,
                    "source": chunk.metadata.get("source", "")
                }
            }
            file.write(json.dumps(record) + "\n")
    print("JSONL file created")