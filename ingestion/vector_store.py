import os
from dotenv import load_dotenv
from google.cloud import aiplatform
from config import env

# Initialize Vertex AI
aiplatform.init(
    project=env.PROJECT_ID,
    location=env.LOCATION
)
# Create vector index
def create_index():
    index = aiplatform.MatchingEngineIndex.create_tree_ah_index(
        display_name="vertex-rag-index",
        contents_delta_uri=f"gs://{env.BUCKET_NAME}",
        dimensions=768,
        approximate_neighbors_count=10,
        distance_measure_type="DOT_PRODUCT_DISTANCE",
    )
    print("Index created")
    print(index.resource_name)
    return index

# Create endpoint
def create_endpoint():
    endpoint = aiplatform.MatchingEngineIndexEndpoint.create(
        display_name="vertex-rag-endpoint",
        public_endpoint_enabled=True
    )
    print(endpoint.resource_name)
    return endpoint 

# Deploy index
def deploy_index(index, endpoint):
    endpoint.deploy_index(
    index=index,
    deployed_index_id="rag_deployed_index"
    )
    print("Index deployed")