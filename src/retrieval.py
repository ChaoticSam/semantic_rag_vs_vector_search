"""
RAGPipeline: orchestrates document ingestion and both retrieval strategies.

Strategy A — Raw Vector Search
    query ──► embed ──► FAISS cosine search ──► top-k chunks

Strategy B — AI-Enhanced Retrieval
    query ──► QueryExpander.expand() ──► embed expanded query
          ──► FAISS cosine search ──► top-k chunks
"""
from __future__ import annotations

from typing import List

from .embeddings import EmbeddingService
from .query_expansion import QueryExpander
from .vector_store import Document, FAISSVectorStore, SearchResult


class RAGPipeline:
    """
    Manages the full lifecycle from raw text ingestion to ranked retrieval.

    Both retrieval strategies share a single FAISS index — only the query
    representation differs between them, which isolates the variable being
    benchmarked.

    Dependencies are injected at construction time to allow test doubles
    (mocked GCP SDK objects) to be substituted without patching globals.
    """

    def __init__(
        self,
        embedding_service: EmbeddingService | None = None,
        query_expander: QueryExpander | None = None,
    ) -> None:
        self._embedder = embedding_service or EmbeddingService()
        self._expander = query_expander or QueryExpander()
        self._store: FAISSVectorStore | None = None

    # ------------------------------------------------------------------
    # Ingestion
    # ------------------------------------------------------------------

    def ingest(self, documents: List[str]) -> None:
        """
        Embed and index a list of raw text strings.

        Must be called before any retrieve_* method.
        Calling ingest() again replaces the existing index.
        """
        embeddings = self._embedder.embed(documents)
        dim = embeddings.shape[1]
        self._store = FAISSVectorStore(dimension=dim)
        docs = [Document(id=i, text=text) for i, text in enumerate(documents)]
        self._store.add(docs, embeddings)

    # ------------------------------------------------------------------
    # Retrieval
    # ------------------------------------------------------------------

    def retrieve_strategy_a(self, query: str, k: int = 3) -> List[SearchResult]:
        """
        Strategy A — Raw Vector Search.

        Embeds the query as-is and performs cosine similarity search.
        No query rewriting; baseline behaviour.
        """
        self._require_ingested()
        vec = self._embedder.embed_one(query)
        return self._store.search(vec, k)

    def retrieve_strategy_b(self, query: str, k: int = 3) -> List[SearchResult]:
        """
        Strategy B — AI-Enhanced Retrieval.

        Expands the query with MockGenerativeModel (or real Gemini in production)
        before embedding, enriching the query vector with related technical terms.
        """
        self._require_ingested()
        expanded = self._expander.expand(query)
        vec = self._embedder.embed_one(expanded)
        return self._store.search(vec, k)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _require_ingested(self) -> None:
        if self._store is None or self._store.size == 0:
            raise RuntimeError(
                "Pipeline has no indexed documents — call ingest() first."
            )
