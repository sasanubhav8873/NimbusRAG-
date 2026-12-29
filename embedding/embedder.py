import numpy as np

from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL


class Embedder:

    def __init__(self):

        self.model = SentenceTransformer(
            EMBEDDING_MODEL,
            device="cpu",
        )

        self.dimension = (
            self.model.get_sentence_embedding_dimension()
        )

    def prepare_chunks(self, chunks):

        tokenizer = self.model.tokenizer
        limit = self.model.max_seq_length
        budget = limit - tokenizer.num_special_tokens_to_add(
            pair=False
        )

        prepared = []

        for chunk in chunks:

            tokens = tokenizer.encode(
                chunk["chunk_text"],
                add_special_tokens=False,
                truncation=False,
            )

            overlap = min(32, budget - 1)
            step = budget - overlap

            for start in range(0, len(tokens), step):

                end = min(start + budget, len(tokens))

                text = tokenizer.decode(
                    tokens[start:end],
                    skip_special_tokens=True,
                )

                prepared.append({
                    **chunk,
                    "chunk_id": f"{chunk['chunk_id']}-{start}",
                    "chunk_text": text,
                    "metadata": {
                        **chunk["metadata"],
                        "token_offset": start,
                    },
                })

                if end >= len(tokens):
                    break

        return prepared

    def embed_texts(self, texts):

        if not texts:
            return np.empty(
                (0, self.dimension),
                dtype=np.float32,
            )

        embeddings = self.model.encode(
            texts,
            batch_size=32,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )

        return embeddings.astype("float32")

    def embed_query(self, query):

        return self.embed_texts([query])