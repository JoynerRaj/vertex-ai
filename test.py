from rag.query_cleaner import clean_query

from rag.response_generator import (
    generate_response
)

print("\nRAG Chatbot Started")
print("Type 'exit' to quit\n")

while True:

    user_query = input(
        "You: "
    )

    if user_query.lower() == "exit":
        break

    cleaned_query = clean_query(
        user_query
    )

    result = generate_response(
        cleaned_query
    )

    print("\nAssistant:")
    print(
        result["answer"]
    )

    print("\nSources:")

    for source in result["sources"]:

        print(
            f"{source['source']} "
            f"(Page {source['page']})"
        )

    print(
        "\n" + "=" * 50
    )