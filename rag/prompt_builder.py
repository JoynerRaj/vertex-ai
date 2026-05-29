def build_prompt(
    history,
    context,
    question
):

    prompt = f"""
You are an intelligent RAG assistant.

Chat History:
{history}

Context:
{context}

Question:
{question}

Answer:
"""

    return prompt