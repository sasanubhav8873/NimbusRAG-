from services.rag_service import RAGService


rag = RAGService()

print("\nNimbus RAG Assistant is ready!")
print("Type 'exit' to stop.")

while True:

    question = input("\nAsk a question: ").strip()

    if question.lower() == "exit":
        break

    if not question:
        continue

    try:

        result = rag.ask(question)

        print("\n--- ANSWER ---")
        print(result["answer"])

        print("\n--- SOURCES ---")

        for source in result["sources"]:

            print(
                f"[Source {source['source_id']}] "
                f"{source['file_name']} "
                f"| Score: {source['score']}"
            )

        print(
            "\nRetrieved chunks:",
            result["retrieved_chunks"],
        )

    except Exception as error:
        print(f"[ERROR] {error}")
