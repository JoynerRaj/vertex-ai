from rag.temporary_retriever import retrieve_docs
from rag.fake_gemini import generate_answer

from rag.memory import (
    save_chat,
    get_chat_history
)

from rag.prompt_builder import (
    build_prompt
)

def generate_response(query):

    docs = retrieve_docs(query)

    context = "\n\n".join(
        [
            doc["text"]
            for doc in docs
        ]
    )

    history = get_chat_history()

    history_text = "\n".join(
        [
            f"User: {item['question']}\nAssistant: {item['answer']}"
            for item in history
        ]
    )

    prompt = build_prompt(
        history=history_text,
        context=context,
        question=query
    )

    answer = generate_answer(prompt)

    save_chat(
        query,
        answer
    )

    return {
        "answer": answer,
        "sources": docs
    }