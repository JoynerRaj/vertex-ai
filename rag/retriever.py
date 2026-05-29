import json

from google.cloud import aiplatform

from rag.embedding import get_query_embedding

PROJECT_ID = "your-project-id"
LOCATION = "us-central1"

from config import *
endpoint = aiplatform.MatchingEngineIndexEndpoint(
    index_endpoint_name=INDEX_ENDPOINT_ID
)

aiplatform.init(
    project=PROJECT_ID,
    location=LOCATION
)

endpoint = aiplatform.MatchingEngineIndexEndpoint(
    index_endpoint_name=INDEX_ENDPOINT_ID
)

with open(
    "metadata/chunks.json",
    "r",
    encoding="utf-8"
) as f:

    CHUNK_METADATA = json.load(f)

def retrieve_docs(query):

    query_embedding = get_query_embedding(query)

    neighbors = endpoint.find_neighbors(
        deployed_index_id=DEPLOYED_INDEX_ID,
        queries=[query_embedding],
        num_neighbors=5
    )

    results = []

    for neighbor in neighbors[0]:

        chunk_id = str(neighbor.id)

        if chunk_id in CHUNK_METADATA:

            results.append(
                CHUNK_METADATA[chunk_id]
            )

    return results