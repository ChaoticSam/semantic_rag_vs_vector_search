"""
Tests for EmbeddingService and MockTextEmbeddingModel.

Key scenarios:
- Output shape and dtype
- Unit-norm guarantee (required for cosine-via-inner-product to be correct)
- Vertex AI interface compatibility
- Dependency injection / mock substitution for GCP SDK
"""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from src.embeddings import EmbeddingService, MockTextEmbeddingModel, TextEmbedding


class TestMockTextEmbeddingModel:
    def test_returns_correct_count(self):
        model = MockTextEmbeddingModel()
        results = model.get_embeddings(["Hello", "World", "Test"])
        assert len(results) == 3

    def test_single_text_returns_one_embedding(self):
        model = MockTextEmbeddingModel()
        results = model.get_embeddings(["single"])
        assert len(results) == 1

    def test_output_type_matches_vertex_ai_interface(self):
        model = MockTextEmbeddingModel()
        result = model.get_embeddings(["sample"])[0]
        assert isinstance(result, TextEmbedding)
        assert hasattr(result, "values")
        assert isinstance(result.values, list)
        assert all(isinstance(v, float) for v in result.values)

    def test_embeddings_are_unit_norm(self):
        model = MockTextEmbeddingModel()
        results = model.get_embeddings(["normalisation test"])
        vec = np.array(results[0].values)
        assert abs(np.linalg.norm(vec) - 1.0) < 1e-5

    def test_semantically_similar_texts_have_high_cosine(self):
        model = MockTextEmbeddingModel()
        results = model.get_embeddings([
            "The cat sat on the mat",
            "A cat was sitting on a mat",
        ])
        a = np.array(results[0].values)
        b = np.array(results[1].values)
        cosine = float(np.dot(a, b))
        assert cosine > 0.9, f"Expected high similarity, got {cosine:.4f}"

    def test_dissimilar_texts_have_lower_cosine(self):
        model = MockTextEmbeddingModel()
        results = model.get_embeddings([
            "Kubernetes auto-scaling configuration",
            "Chocolate cake recipe",
        ])
        a = np.array(results[0].values)
        b = np.array(results[1].values)
        cosine = float(np.dot(a, b))
        assert cosine < 0.6, f"Expected low similarity, got {cosine:.4f}"

    @patch("src.embeddings.SentenceTransformer")
    def test_mocks_underlying_transformer_like_gcp_sdk(self, MockST):
        """
        Demonstrates the same patching pattern used to mock vertexai SDK calls.
        In production tests, `src.embeddings.SentenceTransformer` would be
        replaced by `vertexai.language_models.TextEmbeddingModel`.
        """
        instance = MockST.return_value
        instance.encode.return_value = np.array([[0.6, 0.8]], dtype=np.float32)

        model = MockTextEmbeddingModel()
        result = model.get_embeddings(["any text"])

        assert len(result) == 1
        instance.encode.assert_called_once()


class TestEmbeddingService:
    def test_embed_returns_2d_float32(self):
        service = EmbeddingService()
        result = service.embed(["text one", "text two"])
        assert result.ndim == 2
        assert result.dtype == np.float32
        assert result.shape[0] == 2

    def test_embed_one_returns_1d_array(self):
        service = EmbeddingService()
        result = service.embed_one("single text")
        assert result.ndim == 1

    def test_all_vectors_are_unit_norm(self):
        service = EmbeddingService()
        vectors = service.embed(["alpha", "beta", "gamma"])
        norms = np.linalg.norm(vectors, axis=1)
        np.testing.assert_allclose(norms, 1.0, atol=1e-5)

    def test_uses_injected_model(self):
        mock_model = MagicMock()
        mock_model.get_embeddings.return_value = [
            TextEmbedding(values=[0.6, 0.8])
        ]
        service = EmbeddingService(model=mock_model)
        service.embed(["test"])
        mock_model.get_embeddings.assert_called_once_with(["test"])

    def test_embed_one_consistent_with_embed(self):
        service = EmbeddingService()
        batch = service.embed(["consistency check"])
        single = service.embed_one("consistency check")
        np.testing.assert_allclose(batch[0], single, atol=1e-5)
