import json
import faiss
import numpy as np

from config import DATA_DIR, TOP_K


class VectorStore:

    def __init__(self, dimension=384):

        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)
        self.chunks = []

        self.index_path = DATA_DIR / "faiss.index"
        self.metadata_path = DATA_DIR / "chunks.json"

    def add(self, embeddings, chunks):

        if len(embeddings) != len(chunks):
            raise ValueError("Embedding and chunk count mismatch")

        if not chunks:
            return

        embeddings = np.ascontiguousarray(
            embeddings, dtype=np.float32
        )

        self.index.add(embeddings)
        self.chunks.extend(chunks)

    def search(self, query_embedding, top_k=TOP_K):

        if self.index.ntotal == 0:
            return []

        if top_k <= 0:
            raise ValueError("top_k must be positive")

        top_k = min(top_k, self.index.ntotal)

        query_embedding = np.ascontiguousarray(
            query_embedding, dtype=np.float32
        )

        scores, indices = self.index.search(
            query_embedding,
            top_k,
        )

        results = []

        for score, idx in zip(scores[0], indices[0]):

            if idx < 0:
                continue

            results.append({
                **self.chunks[int(idx)],
                "score": float(score),
            })

        return results

    def save(self):

        faiss.write_index(
            self.index,
            str(self.index_path),
        )

        self.metadata_path.write_text(
            json.dumps(
                self.chunks,
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

    def load(self):

        if not self.index_path.exists():
            return False

        if not self.metadata_path.exists():
            return False

        index = faiss.read_index(
            str(self.index_path)
        )

        chunks = json.loads(
            self.metadata_path.read_text(
                encoding="utf-8"
            )
        )

        if index.ntotal != len(chunks):
            raise ValueError("Index and metadata mismatch")

        if index.d != self.dimension:
            raise ValueError("Vector dimension mismatch")

        self.index = index
        self.chunks = chunks

        return True

    def count(self):

        return self.index.ntotal
