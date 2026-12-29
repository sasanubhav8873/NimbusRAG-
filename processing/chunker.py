import hashlib

from config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_document(text, metadata):

    if CHUNK_SIZE <= 0 or not 0 <= CHUNK_OVERLAP < CHUNK_SIZE:
        raise ValueError("Invalid chunk configuration")

    words = text.split()
    chunks = []

    step = CHUNK_SIZE - CHUNK_OVERLAP

    for start in range(0, len(words), step):

        end = min(start + CHUNK_SIZE, len(words))
        chunk_text = " ".join(words[start:end])

        chunk_id = hashlib.sha256(
            f"{metadata['doc_id']}:{start}:{chunk_text}".encode()
        ).hexdigest()

        chunks.append({
            "chunk_id": chunk_id,
            "chunk_text": chunk_text,
            "metadata": {
                **metadata,
                "chunk_index": len(chunks),
                "start_word": start,
                "end_word": end,
            },
        })

        if end >= len(words):
            break

    return chunks
