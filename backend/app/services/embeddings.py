"""Embedder interface + LocalBGEEmbedder (default, CPU, sovereign).

Embeddings are generated LOCALLY — document text never leaves the machine for
embedding. BGE models want an instruction prefix on the QUERY side only, not on
stored passages; we apply EMBEDDING_QUERY_PREFIX in `embed_query`.

Vectors are L2-normalized so pgvector cosine distance behaves as expected.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Protocol

from app.config import settings


class Embedder(Protocol):
    @property
    def dim(self) -> int: ...
    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...
    def embed_query(self, text: str) -> list[float]: ...


class LocalBGEEmbedder:
    def __init__(self, model_name: str | None = None) -> None:
        from sentence_transformers import SentenceTransformer

        self.model_name = model_name or settings.embedding_model
        self._model = SentenceTransformer(self.model_name, device="cpu")
        actual = self._model.get_sentence_embedding_dimension()
        if actual != settings.embedding_dim:
            raise ValueError(
                f"EMBEDDING_DIM={settings.embedding_dim} but model "
                f"'{self.model_name}' produces {actual}-dim vectors. These MUST "
                f"match the VECTOR(...) column in the migration."
            )
        self._dim = actual

    @property
    def dim(self) -> int:
        return self._dim

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        vecs = self._model.encode(
            texts, normalize_embeddings=True, convert_to_numpy=True, batch_size=32
        )
        return [v.tolist() for v in vecs]

    def embed_query(self, text: str) -> list[float]:
        prefixed = f"{settings.embedding_query_prefix} {text}".strip()
        vec = self._model.encode(
            [prefixed], normalize_embeddings=True, convert_to_numpy=True
        )[0]
        return vec.tolist()


@lru_cache
def get_embedder() -> Embedder:
    """Cached so the model loads once per process."""
    return LocalBGEEmbedder()
