from connectors.google_drive import GoogleDriveConnector
from processing.parser import DocumentParser
from processing.cleaner import clean_text
from processing.chunker import chunk_document
from embedding.embedder import Embedder


connector = GoogleDriveConnector()
embedder = Embedder()

all_chunks = []

for file in connector.list_files():

    if file["folder_path"].startswith(
        ("Restricted/", "Archive/")
    ):
        continue

    if file["mimeType"] not in DocumentParser.SUPPORTED_TYPES:
        continue

    try:

        content = connector.download_file(file)

        text = DocumentParser.parse(
            content,
            file["mimeType"],
        )

        text = clean_text(text)

        metadata = {
            "doc_id": file["id"],
            "file_name": file["name"],
            "source": "gdrive",
            "folder_path": file["folder_path"],
            "modified_time": file.get("modifiedTime"),
            "web_view_link": file.get("webViewLink"),
        }

        chunks = chunk_document(text, metadata)
        chunks = embedder.prepare_chunks(chunks)

        all_chunks.extend(chunks)

        print(f"[SUCCESS] {file['name']}: {len(chunks)} chunks")

    except Exception as error:

        print(f"[FAILED] {file['name']}: {error}")


embeddings = embedder.embed_texts(
    [chunk["chunk_text"] for chunk in all_chunks]
)

print("\n--- EMBEDDING SUMMARY ---")
print("Total chunks:", len(all_chunks))
print("Embedding shape:", embeddings.shape)
print("Vector dimension:", embedder.dimension)

from search.vector_store import VectorStore

store = VectorStore(embedder.dimension)

store.add(embeddings, all_chunks)
store.save()

print("\n--- FAISS SUMMARY ---")
print("Stored vectors:", store.count())
print("FAISS index saved successfully")
