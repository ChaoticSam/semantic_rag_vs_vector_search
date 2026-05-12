"""
FAISS-backed vector store using cosine similarity.

Cosine similarity is computed via inner product on L2-normalised vectors
(IndexFlatIP), which is mathematically equivalent and faster than explicit
cosine distance computation.

Why cosine over Euclidean?
  Cosine captures the semantic direction (angle) between embeddings, not their
  magnitude. Two texts on the same topic produce embeddings pointing in similar
  directions regardless of text length — cosine handles this correctly.
  Euclidean distance conflates direction with magnitude and degrades for
  variable-length inputs, making it unsuitable for text retrieval.

Vertex AI migration path: see README.md § "Migrating to Vertex AI Vector Search".
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

import faiss
import numpy as np


@dataclass
class Document:
    id: int
    text: str
    metadata: dict = field(default_factory=dict)


@dataclass
class SearchResult:
    document: Document
    score: float  # cosine similarity in [−1, 1]; higher = more similar


class FAISSVectorStore:
    """
    Exact nearest-neighbour store backed by faiss.IndexFlatIP.

    All vectors must be L2-normalised before insertion so that inner product
    equals cosine similarity. EmbeddingService.embed() guarantees this.
    """

    def __init__(self, dimension: int) -> None:
        self._dim = dimension
        self._index = faiss.IndexFlatIP(dimension)
        self._documents: List[Document] = []

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------

    def add(self, documents: List[Document], embeddings: np.ndarray) -> None:
        """
        Index documents with their pre-computed, L2-normalised embeddings.

        Args:
            documents:  list of Document objects (length N).
            embeddings: float32 array of shape (N, D).
        """
        if embeddings.shape != (len(documents), self._dim):
            raise ValueError(
                f"Shape mismatch: expected ({len(documents)}, {self._dim}), "
                f"got {embeddings.shape}"
            )
        self._index.add(embeddings.astype(np.float32))
        self._documents.extend(documents)

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------

    def search(self, query_vector: np.ndarray, k: int = 3) -> List[SearchResult]:
        """
        Return the top-k most similar documents by cosine similarity.

        Args:
            query_vector: 1-D float32 array (must be L2-normalised).
            k:            number of results to return.

        Returns:
            List of SearchResult sorted by descending score.
        """
        q = query_vector.astype(np.float32).reshape(1, -1)
        effective_k = min(k, len(self._documents))
        scores, indices = self._index.search(q, effective_k)

        results: List[SearchResult] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            results.append(
                SearchResult(document=self._documents[idx], score=float(score))
            )
        return results

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def size(self) -> int:
        return self._index.ntotal
