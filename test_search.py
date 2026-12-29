from embedding.embedder import Embedder
from search.vector_store import VectorStore


embedder = Embedder()
store = VectorStore(embedder.dimension)

if not store.load():
    raise RuntimeError("FAISS index not found")

print("Loaded vectors:", store.count())

while True:

    question = input("\nEnter your question: ").strip()

    if question.lower() == "exit":
        break

    if not question:
        continue

    query_embedding = embedder.embed_query(question)

    results = store.search(query_embedding, top_k=5)

    for i, result in enumerate(results, start=1):

        print(f"\n--- Result {i} ---")
        print("Score:", round(result["score"], 4))
        print("Source:", result["metadata"]["file_name"])
        print("Text:", result["chunk_text"])