"""
Embedding service using sentence-transformers to simulate
Vertex AI textembedding-gecko behaviour locally.

Production swap-out:
    from vertexai.language_models import TextEmbeddingModel
    model = TextEmbeddingModel.from_pretrained("textembedding-gecko@003")
    embeddings = model.get_embeddings(texts)  # same interface as MockTextEmbeddingModel
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer


@dataclass
class TextEmbedding:
    """Mirrors the vertexai.language_models.TextEmbedding dataclass."""
    values: List[float]


class MockTextEmbeddingModel:
    """
    Drop-in local replacement for vertexai.language_models.TextEmbeddingModel.

    Uses sentence-transformers/all-MiniLM-L6-v2 (384-dim, ~22 MB) which closely
    approximates gecko's semantic retrieval quality while running fully offline.

    The public API surface intentionally matches the Vertex AI SDK so tests can
    patch this class exactly as they would patch the real GCP model.
    """

    _DEFAULT_MODEL = "all-MiniLM-L6-v2"

    def __init__(self, model_name: str = _DEFAULT_MODEL) -> None:
        self._encoder = SentenceTransformer(model_name)

    def get_embeddings(self, texts: List[str]) -> List[TextEmbedding]:
        """Mirrors TextEmbeddingModel.get_embeddings(texts) → List[TextEmbedding]."""
        vectors = self._encoder.encode(texts, normalize_embeddings=True)
        return [TextEmbedding(values=v.tolist()) for v in vectors]


class EmbeddingService:
    """
    Thin orchestration layer over an embedding model.

    Accepts any object that exposes .get_embeddings(texts) so the real
    Vertex AI model can replace MockTextEmbeddingModel with zero changes here.
    """

    def __init__(self, model: MockTextEmbeddingModel | None = None) -> None:
        self._model = model or MockTextEmbeddingModel()

    def embed(self, texts: List[str]) -> np.ndarray:
        """Return a (N, D) float32 array of L2-normalised embedding vectors."""
        embeddings = self._model.get_embeddings(texts)
        vectors = np.array([e.values for e in embeddings], dtype=np.float32)
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        return vectors / np.maximum(norms, 1e-10)

    def embed_one(self, text: str) -> np.ndarray:
        """Convenience wrapper: returns a 1-D float32 vector for a single text."""
        return self.embed([text])[0]
