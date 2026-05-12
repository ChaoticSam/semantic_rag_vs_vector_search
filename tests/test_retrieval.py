"""
Tests for RAGPipeline, QueryExpander, and MockGenerativeModel.

Covers:
- Pipeline lifecycle (ingest → retrieve)
- Strategy A does NOT call query expander
- Strategy B DOES call query expander
- Dependency injection for mocking the GCP SDK (EmbeddingService + GenerativeModel)
- MockGenerativeModel matches the vertexai.GenerativeModel interface
"""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from src.embeddings import EmbeddingService, TextEmbedding
from src.query_expansion import (
    MockGenerativeModel,
    QueryExpander,
    _GenerateContentResponse,
)
from src.retrieval import RAGPipeline
from src.vector_store import SearchResult

SAMPLE_CORPUS = [
    "The system uses horizontal scaling to handle load spikes and peak traffic.",
    "OAuth2 tokens are used for authentication and authorisation across services.",
    "Data is replicated across three availability zones for resilience and consistency.",
    "A Redis cache reduces database pressure during high-concurrency periods.",
    "Rate limiting prevents any single client from exhausting shared resources.",
]


# ---------------------------------------------------------------------------
# RAGPipeline — lifecycle
# ---------------------------------------------------------------------------

class TestRAGPipelineLifecycle:
    def test_raises_if_retrieve_before_ingest(self):
        pipe = RAGPipeline()
        with pytest.raises(RuntimeError, match="ingest"):
            pipe.retrieve_strategy_a("query")

    def test_raises_strategy_b_before_ingest(self):
        pipe = RAGPipeline()
        with pytest.raises(RuntimeError, match="ingest"):
            pipe.retrieve_strategy_b("query")

    def test_ingest_replaces_index(self):
        pipe = RAGPipeline()
        pipe.ingest(["first corpus doc"])
        pipe.ingest(SAMPLE_CORPUS)
        results = pipe.retrieve_strategy_a("scaling", k=1)
        assert len(results) == 1


# ---------------------------------------------------------------------------
# RAGPipeline — Strategy A
# ---------------------------------------------------------------------------

class TestStrategyA:
    @pytest.fixture
    def pipeline(self):
        p = RAGPipeline()
        p.ingest(SAMPLE_CORPUS)
        return p

    def test_returns_k_results(self, pipeline):
        assert len(pipeline.retrieve_strategy_a("scaling", k=3)) == 3

    def test_returns_search_result_instances(self, pipeline):
        results = pipeline.retrieve_strategy_a("authentication", k=1)
        assert isinstance(results[0], SearchResult)

    def test_does_not_call_query_expander(self):
        mock_expander = MagicMock(spec=QueryExpander)
        pipe = RAGPipeline(query_expander=mock_expander)
        pipe.ingest(SAMPLE_CORPUS)
        pipe.retrieve_strategy_a("load handling", k=1)
        mock_expander.expand.assert_not_called()

    def test_scores_are_floats_in_valid_range(self, pipeline):
        results = pipeline.retrieve_strategy_a("caching strategy", k=3)
        for r in results:
            assert isinstance(r.score, float)
            assert -1.0 <= r.score <= 1.0 + 1e-5


# ---------------------------------------------------------------------------
# RAGPipeline — Strategy B
# ---------------------------------------------------------------------------

class TestStrategyB:
    @pytest.fixture
    def pipeline(self):
        p = RAGPipeline()
        p.ingest(SAMPLE_CORPUS)
        return p

    def test_returns_k_results(self, pipeline):
        assert len(pipeline.retrieve_strategy_b("authentication", k=2)) == 2

    def test_calls_query_expander_once(self):
        mock_expander = MagicMock(spec=QueryExpander)
        mock_expander.expand.return_value = "expanded query about load and scaling"
        pipe = RAGPipeline(query_expander=mock_expander)
        pipe.ingest(SAMPLE_CORPUS)
        pipe.retrieve_strategy_b("load handling", k=1)
        mock_expander.expand.assert_called_once_with("load handling")

    def test_expanded_query_is_passed_to_embedder(self):
        """
        Verifies the full Strategy B chain:
        query → expander.expand() → embedder.embed_one() → store.search()
        """
        mock_expander = MagicMock(spec=QueryExpander)
        mock_expander.expand.return_value = "JWT OAuth2 token authentication RBAC"

        mock_embedder = MagicMock(spec=EmbeddingService)
        dim = 8
        base_vec = np.random.rand(3, dim).astype(np.float32)
        base_vec /= np.linalg.norm(base_vec, axis=1, keepdims=True)
        mock_embedder.embed.return_value = base_vec

        query_vec = np.random.rand(dim).astype(np.float32)
        query_vec /= np.linalg.norm(query_vec)
        mock_embedder.embed_one.return_value = query_vec

        pipe = RAGPipeline(
            embedding_service=mock_embedder,
            query_expander=mock_expander,
        )
        pipe.ingest(["doc a", "doc b", "doc c"])
        pipe.retrieve_strategy_b("auth", k=1)

        mock_expander.expand.assert_called_once_with("auth")
        mock_embedder.embed_one.assert_called_once_with("JWT OAuth2 token authentication RBAC")


# ---------------------------------------------------------------------------
# Mocking the GCP SDK — dependency injection pattern
# ---------------------------------------------------------------------------

class TestGCPSDKMocking:
    def test_custom_embedding_model_via_injection(self):
        """
        Shows how to swap in a mocked vertexai.TextEmbeddingModel via the
        EmbeddingService constructor — the same pattern used for GCP SDK mocking.
        """
        dim = 6
        mock_vertex_model = MagicMock()
        mock_vertex_model.get_embeddings.return_value = [
            TextEmbedding(values=[1.0, 0.0, 0.0, 0.0, 0.0, 0.0])
            for _ in range(len(SAMPLE_CORPUS))
        ]

        service = EmbeddingService(model=mock_vertex_model)
        pipe = RAGPipeline(embedding_service=service)
        pipe.ingest(SAMPLE_CORPUS)

        mock_vertex_model.get_embeddings.assert_called_once()

    def test_custom_generative_model_via_injection(self):
        """
        Shows how to swap in a mocked vertexai.GenerativeModel via the
        QueryExpander constructor — the same pattern used for GCP SDK mocking.
        """
        mock_gemini = MagicMock()
        mock_gemini.generate_content.return_value = _GenerateContentResponse(
            text="scaled query: auto-scaling load balancing horizontal pods"
        )

        expander = QueryExpander(model=mock_gemini)
        pipe = RAGPipeline(query_expander=expander)
        pipe.ingest(SAMPLE_CORPUS)
        pipe.retrieve_strategy_b("peak load", k=1)

        mock_gemini.generate_content.assert_called_once()


# ---------------------------------------------------------------------------
# MockGenerativeModel — interface and expansion logic
# ---------------------------------------------------------------------------

class TestMockGenerativeModel:
    def test_response_has_text_attribute(self):
        """Must mirror vertexai GenerateContentResponse."""
        model = MockGenerativeModel()
        response = model.generate_content('Query: "some query"')
        assert hasattr(response, "text")
        assert isinstance(response.text, str)

    def test_expands_peak_load_query(self):
        model = MockGenerativeModel()
        expander = QueryExpander(model=model)
        expanded = expander.expand("How does the system handle peak load?")
        assert any(term in expanded for term in ("auto-scaling", "load balancing", "horizontal scaling"))

    def test_expands_authentication_query(self):
        model = MockGenerativeModel()
        expander = QueryExpander(model=model)
        expanded = expander.expand("How is user authentication implemented?")
        assert any(term in expanded for term in ("OAuth2", "JWT", "mTLS"))

    def test_expands_consistency_query(self):
        model = MockGenerativeModel()
        expander = QueryExpander(model=model)
        expanded = expander.expand("What are the consistency guarantees?")
        assert any(term in expanded for term in ("CAP theorem", "eventual consistency", "quorum"))

    def test_unknown_query_returned_unchanged(self):
        model = MockGenerativeModel()
        expander = QueryExpander(model=model)
        query = "What is the corporate cafeteria menu?"
        result = expander.expand(query)
        assert result == query

    @patch("src.query_expansion.MockGenerativeModel.generate_content")
    def test_can_patch_generate_content_like_vertex_ai(self, mock_generate):
        """
        Demonstrates patching generate_content the same way production tests
        would patch vertexai.generative_models.GenerativeModel.generate_content.
        """
        mock_generate.return_value = _GenerateContentResponse(
            text="patched expanded query"
        )
        model = MockGenerativeModel()
        expander = QueryExpander(model=model)
        result = expander.expand("any query")

        assert result == "patched expanded query"
        mock_generate.assert_called_once()
