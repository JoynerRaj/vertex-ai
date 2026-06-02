"""
rag/response_generator.py

Orchestrates the full RAG pipeline:
  1. Retrieve relevant chunks from Pinecone
  2. Build a prompt with chat history + context
  3. Call Gemini to generate an answer
  4. Save the exchange to in-memory chat history
"""
import google.generativeai as genai

from rag.retriever import retrieve_docs
from rag.memory import save_chat, get_chat_history
from rag.prompt_builder import build_prompt
from config import env, setup_google_credentials

_gemini_model = None


def _get_gemini():
    global _gemini_model
    if _gemini_model is None:
        setup_google_credentials()
        genai.configure(api_key=env.GEMINI_API_KEY)
        _gemini_model = genai.GenerativeModel(
            model_name=env.GEMINI_MODEL,
            generation_config=genai.GenerationConfig(
                temperature=env.TEMPERATURE,
                max_output_tokens=env.MAX_OUTPUT_TOKENS,
            )
        )
    return _gemini_model


def generate_response(query: str, top_k: int = None):
    """
    Full RAG pipeline: retrieve → prompt → generate → remember.

    Parameters:
    ----------
    query : str
        The user's (already cleaned) question.

    top_k : int, optional
        Number of chunks to retrieve. Defaults to env.TOP_K_RESULTS.

    Returns:
    -------
    dict with keys:
        'answer' : str   — Gemini's response
        'sources' : list — Retrieved chunks [{'score': float, 'text': str}]
    """
    k = top_k or env.TOP_K_RESULTS

    # 1 — Retrieve relevant chunks
    docs = retrieve_docs(query, top_k=k)

    context = "\n\n".join(doc["text"] for doc in docs)

    # 2 — Build prompt with chat history
    history = get_chat_history()
    history_text = "\n".join(
        f"User: {item['question']}\nAssistant: {item['answer']}"
        for item in history
    )

    prompt = build_prompt(
        history=history_text,
        context=context,
        question=query
    )

    # 3 — Generate answer with Gemini
    model = _get_gemini()
    response = model.generate_content(prompt)
    answer = response.text.strip()

    # 4 — Persist to in-memory chat history
    save_chat(query, answer)

    return {
        "answer": answer,
        "sources": docs
    }