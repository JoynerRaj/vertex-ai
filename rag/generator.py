from langchain_google_vertexai import VertexAI
from langchain_core.prompts import PromptTemplate
from config import env
import vertexai

# Initialize Vertex AI
vertexai.init(
    project=env.PROJECT_ID,
    location=env.LOCATION
)

# Initialize Gemini LLM
llm = VertexAI(model_name="gemini-2.5-flash")

# Define prompt template
prompt_template = PromptTemplate.from_template(
    """You are a helpful AI assistant for a local RAG system.
You have been provided with the following context documents retrieved from a vector database.
Use this context to answer the user's question. If the answer is not in the context, say "I cannot find the answer in the uploaded documents."

Context:
{context}

User Question:
{question}

Answer:"""
)

def generate_answer(query, context):
    """
    Generate an answer using Gemini LLM based on the provided context.
    """
    prompt = prompt_template.format(context=context, question=query)
    response = llm.invoke(prompt)
    return response
