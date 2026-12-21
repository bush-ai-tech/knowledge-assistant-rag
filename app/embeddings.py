"""Embedding backends.

The default is a small local model (bge-small-en-v1.5, 384 dims) run on CPU with
fastembed/ONNX, so documents never leave the company network.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Protocol

import numpy as np

from .config import get_settings


class Embedder(Protocol):
    dim: int

    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...
    def embed_query(self, text: str) -> list[float]: ...


class FastEmbedder:
    # bge models expect this instruction in front of short retrieval queries
    QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

    def __init__(self, model_name: str, dim: int):
        from fastembed import TextEmbedding

        self.model = TextEmbedding(model_name)
        self.dim = dim
        self._prefix = self.QUERY_PREFIX if "bge" in model_name.lower() else ""

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [v.tolist() for v in self.model.embed(texts)]

    def embed_query(self, text: str) -> list[float]:
        return next(iter(self.model.embed([self._prefix + text]))).tolist()


class HashingEmbedder:
    """Deterministic bag-of-words hashing embedder. Used only in unit tests."""

    def __init__(self, dim: int = 384):
        self.dim = dim

    def _vec(self, text: str) -> list[float]:
        v = np.zeros(self.dim)
        for tok in text.lower().split():
            v[hash(tok.strip(".,:;()")) % self.dim] += 1.0
        n = np.linalg.norm(v)
        return (v / n if n else v).tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vec(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vec(text)


@lru_cache
def get_embedder() -> Embedder:
    s = get_settings()
    return FastEmbedder(s.embedding_model, s.embedding_dim)
