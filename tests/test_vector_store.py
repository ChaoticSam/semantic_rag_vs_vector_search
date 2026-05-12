"""
Tests for FAISSVectorStore.

Validates cosine similarity search correctness, result ordering,
shape enforcement, and edge cases.
"""
from __future__ import annotations

import numpy as np
import pytest

from src.vector_store import Document, FAISSVectorStore, SearchResult


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def four_dim_store() -> FAISSVectorStore:
    """Store with 3 orthonormal documents in R^4."""
    store = FAISSVectorStore(dimension=4)
    docs = [
        Document(id=0, text="Alpha — load balancing"),
        Document(id=1, text="Beta — authentication"),
        Document(id=2, text="Gamma — consistency"),
    ]
    vecs = np.array([
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
    ], dtype=np.float32)
    store.add(docs, vecs)
    return store


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestFAISSVectorStore:
    def test_size_after_add(self, four_dim_store):
        assert four_dim_store.size == 3

    def test_initial_size_is_zero(self):
        store = FAISSVectorStore(dimension=4)
        assert store.size == 0

    def test_top_result_matches_query_direction(self, four_dim_store):
        query = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
        results = four_dim_store.search(query, k=1)
        assert results[0].document.id == 0
        assert results[0].document.text == "Alpha — load balancing"

    def test_scores_descending(self, four_dim_store):
        query = np.array([0.9, 0.4, 0.1, 0.0], dtype=np.float32)
        query /= np.linalg.norm(query)
        results = four_dim_store.search(query, k=3)
        scores = [r.score for r in results]
        assert scores == sorted(scores, reverse=True)

    def test_k_limits_result_count(self, four_dim_store):
        query = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
        assert len(four_dim_store.search(query, k=1)) == 1
        assert len(four_dim_store.search(query, k=2)) == 2
        assert len(four_dim_store.search(query, k=3)) == 3

    def test_k_capped_at_store_size(self, four_dim_store):
        query = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
        results = four_dim_store.search(query, k=100)
        assert len(results) == 3

    def test_identical_direction_score_is_one(self, four_dim_store):
        query = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
        results = four_dim_store.search(query, k=1)
        assert abs(results[0].score - 1.0) < 1e-5

    def test_orthogonal_query_scores_near_zero(self, four_dim_store):
        query = np.array([0.0, 0.0, 0.0, 1.0], dtype=np.float32)
        results = four_dim_store.search(query, k=3)
        for r in results:
            assert abs(r.score) < 1e-5

    def test_result_type_is_search_result(self, four_dim_store):
        query = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
        results = four_dim_store.search(query, k=1)
        assert isinstance(results[0], SearchResult)
        assert isinstance(results[0].document, Document)

    def test_shape_mismatch_raises(self):
        store = FAISSVectorStore(dimension=4)
        docs = [Document(id=0, text="test")]
        wrong_shape = np.array([[1.0, 0.0]], dtype=np.float32)  # dim=2, not 4
        with pytest.raises(ValueError, match="Shape mismatch"):
            store.add(docs, wrong_shape)

    def test_metadata_preserved(self):
        store = FAISSVectorStore(dimension=2)
        doc = Document(id=99, text="meta test", metadata={"source": "wiki"})
        vec = np.array([[1.0, 0.0]], dtype=np.float32)
        store.add([doc], vec)
        results = store.search(np.array([1.0, 0.0], dtype=np.float32), k=1)
        assert results[0].document.metadata["source"] == "wiki"
