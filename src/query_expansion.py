"""
Query expansion via a mocked GenerativeModel.

The public interface deliberately mirrors vertexai.generative_models.GenerativeModel
so the real Gemini model can replace MockGenerativeModel in production:

    Production swap-out:
        import vertexai
        from vertexai.generative_models import GenerativeModel
        vertexai.init(project="my-project", location="us-central1")
        model = GenerativeModel("gemini-1.5-pro")
        # QueryExpander(model=model) — no other changes needed
"""
from __future__ import annotations

import re
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Vertex AI interface mirror
# ---------------------------------------------------------------------------

@dataclass
class _GenerateContentResponse:
    """Mirrors vertexai GenerateContentResponse — exposes a .text attribute."""
    text: str


class MockGenerativeModel:
    """
    Deterministic, offline replacement for vertexai.generative_models.GenerativeModel.

    Expands queries by appending technical synonyms keyed on domain concepts
    found in the input. Produces consistent, testable output without any network
    calls or API credentials.

    The single public method generate_content(prompt) matches the Vertex AI SDK
    signature so tests can patch this class exactly as they would patch the real
    GCP GenerativeModel.
    """

    # Each entry maps a keyword/phrase (matched against the lower-cased query) to a
    # string of technical synonyms the real Gemini model would inject.
    # Two kinds of patterns are included:
    #   1. Technical terms — match queries already using domain vocabulary.
    #   2. Lay/paraphrase terms — match colloquial descriptions so drastic-vocab
    #      queries still get expanded (e.g. "shipped to users" → CI/CD terms).
    _EXPANSIONS: dict[str, str] = {
        # --- Load / scaling ---
        "peak load": (
            "traffic spikes, auto-scaling policies, horizontal pod autoscaling, "
            "load balancing algorithms, connection pooling, rate limiting, "
            "resource saturation, throughput, latency under high concurrency, "
            "predictive scaling, cluster autoscaler, flash-sale demand surge"
        ),
        "traffic spike": (
            "horizontal pod autoscaling, cluster autoscaler, load balancer, "
            "rate limiting, burst traffic, resource saturation, throughput"
        ),
        "too many user": (
            "auto-scaling, horizontal scaling, load balancing, "
            "connection pooling, rate limiting, request queuing, throughput limits"
        ),

        # --- Database / replication / consistency ---
        "consistency": (
            "CAP theorem, eventual consistency, strong consistency, "
            "quorum reads/writes, conflict resolution, replication lag, "
            "multi-region replication, read-your-writes guarantee, "
            "two-phase commit, transaction atomicity"
        ),
        "replicat": (
            "primary-replica topology, synchronous vs asynchronous replication, "
            "replication lag, automated failover, read replica, availability zones, "
            "point-in-time recovery, replica promotion"
        ),
        "shard": (
            "horizontal sharding, consistent hashing, shard partitioning, "
            "tenant-aware routing, query parallelism, partition key"
        ),
        "database node": (
            "replica promotion, automated failover, high availability, "
            "replication lag, point-in-time recovery, primary election"
        ),
        "node goes down": (
            "automated failover, replica promotion, health check, "
            "service discovery, circuit breaker, fault tolerance"
        ),

        # --- Authentication / authorisation / zero-trust ---
        "authenticat": (
            "OAuth 2.0, OpenID Connect, JWT access tokens, RS256 asymmetric signing, "
            "multi-factor authentication, hardware security keys, "
            "zero-trust architecture, token expiry and refresh, "
            "identity provider, credential rotation"
        ),
        "authoriz": (
            "role-based access control (RBAC), attribute-based access control (ABAC), "
            "fine-grained permission scopes, policy enforcement, identity federation, "
            "zero-trust, least-privilege access"
        ),
        "zero-trust": (
            "mutual TLS, mTLS, service identity certificates, "
            "continuous authentication, network segmentation, lateral movement prevention, "
            "secrets management, audit logging"
        ),
        # Lay paraphrases for auth
        "who is allowed": (
            "OAuth 2.0, JWT access tokens, role-based access control (RBAC), "
            "zero-trust architecture, identity provider, MFA, "
            "attribute-based access control, permission scopes"
        ),
        "allowed to access": (
            "OAuth 2.0, RBAC, ABAC, zero-trust, JWT, identity federation, "
            "least-privilege, policy enforcement, service-to-service mTLS"
        ),
        "know who": (
            "identity verification, OAuth 2.0, OpenID Connect, JWT, "
            "multi-factor authentication, zero-trust, service identity certificates"
        ),
        "verify.*identity": (
            "OAuth 2.0, OpenID Connect, JWT tokens, RS256, "
            "multi-factor authentication, zero-trust architecture"
        ),

        # --- Caching ---
        "cache": (
            "Redis cluster, distributed cache, write-through, write-behind, "
            "LRU eviction, TTL expiration, cache stampede prevention, "
            "request coalescing, distributed locking, CDN edge caching"
        ),

        # --- Microservices / messaging ---
        "microservice": (
            "service mesh, sidecar proxy, service discovery, circuit breaker, "
            "bulkhead pattern, API gateway, event-driven architecture, "
            "Kafka consumer groups, inter-service communication"
        ),
        "distribut": (
            "distributed nodes, consensus protocol, partition tolerance, "
            "split-brain, quorum, leader election, horizontal scalability, "
            "availability zones, fault-tolerant replication"
        ),

        # --- Observability / tracing ---
        "observabilit": (
            "distributed tracing, OpenTelemetry, Prometheus metrics, Grafana dashboards, "
            "p95/p99 latency, error rate, structured logging, anomaly detection, "
            "mean time to detection (MTTD), mean time to recovery (MTTR), "
            "trace identifier propagation, alerting and escalation"
        ),
        "tracing": (
            "distributed trace, span, OpenTelemetry, trace propagation, "
            "latency bottleneck identification, service dependency graph, "
            "request flow reconstruction"
        ),

        # --- CI/CD / deployment ---
        "deploy": (
            "blue-green deployment, canary release, rolling update, automated rollback, "
            "infrastructure-as-code, container image, immutable build artifact, "
            "progressive traffic shaping, deployment pipeline"
        ),
        "ci/cd": (
            "continuous integration, continuous deployment, pipeline automation, "
            "canary deployment, blue-green deployment, rollback controller, "
            "infrastructure-as-code, build artifact, security scanning, "
            "contract verification, branch protection"
        ),
        "pipeline": (
            "CI/CD pipeline, build automation, test suite execution, "
            "static analysis, container image generation, deployment workflow, "
            "artifact registry, rollback"
        ),
        # Lay paraphrases for CI/CD
        "shipped to user": (
            "canary deployment, blue-green deployment, rolling update, "
            "automated rollback, CI/CD pipeline, progressive traffic shaping, "
            "immutable build artifact, deployment frequency"
        ),
        "safely ship": (
            "canary release, blue-green deployment, automated rollback, "
            "CI/CD pipeline, traffic shaping, feature flag, deployment validation"
        ),
        "taking the system down": (
            "zero-downtime deployment, blue-green deployment, rolling update, "
            "canary release, automated rollback, high availability"
        ),
        "without downtime": (
            "blue-green deployment, rolling update, canary release, "
            "zero-downtime deployment, automated rollback"
        ),
        "release.*production": (
            "canary deployment, blue-green deployment, CI/CD pipeline, "
            "rolling update, deployment gate, automated rollback"
        ),

        # --- Search / indexing ---
        "search": (
            "inverted index, distributed sharding, TF-IDF, BM25 ranking, "
            "semantic search, vector similarity, dense embeddings, "
            "transformer-based language model, query ranking, near real-time indexing"
        ),
        "index": (
            "inverted index, shard allocation, document ingestion, tokenization, "
            "real-time indexing, relevance scoring, distributed search, "
            "Apache Kafka ingestion pipeline"
        ),
        # Lay paraphrases for search
        "find.*relevant": (
            "inverted index, BM25 ranking, TF-IDF, semantic search, "
            "dense embeddings, transformer model, vector similarity, "
            "relevance scoring, query expansion"
        ),
        "relevant content": (
            "inverted index, BM25, TF-IDF, semantic retrieval, dense embeddings, "
            "ranking model, click-through feedback, relevance scoring"
        ),
        "large dataset": (
            "distributed indexing, horizontal shard allocation, inverted index, "
            "parallel query execution, BM25, near real-time ingestion"
        ),
        "surface.*content": (
            "ranking algorithm, BM25, TF-IDF, semantic search, vector similarity, "
            "inverted index, dense embedding retrieval"
        ),

        # --- Compiler / static analysis ---
        "compil": (
            "compiler optimization, static code analysis, intermediate representation, "
            "dead code elimination, loop unrolling, escape analysis, "
            "race condition detection, dependency graph, register allocation"
        ),
        # Lay paraphrases for compiler / code quality
        "catch bug": (
            "static code analysis, compiler optimization, race condition detection, "
            "null reference detection, dependency graph analysis, "
            "dead code elimination, security-focused static analysis"
        ),
        "performance problem": (
            "compiler optimization, loop unrolling, escape analysis, "
            "register allocation, dead code elimination, profiling, "
            "static analysis, runtime inefficiency detection"
        ),
        "code.*production": (
            "static code analysis, CI/CD pipeline, security scanning, "
            "compiler optimization, contract testing, deployment gate"
        ),
        "before.*release": (
            "static analysis, compiler optimization, unit testing, "
            "security scanning, dead code detection, dependency audit"
        ),
        "quality.*code": (
            "static code analysis, compiler optimization, race condition detection, "
            "dependency graph, security scanning, code complexity metrics"
        ),
        "bug.*release": (
            "static code analysis, compiler optimization, test suite, "
            "security-focused analysis, dependency audit, dead code detection"
        ),
    }

    def generate_content(self, prompt: str) -> _GenerateContentResponse:
        """Expands the query embedded inside *prompt* and returns a response object."""
        query = self._extract_query(prompt)
        expanded = self._expand(query)
        return _GenerateContentResponse(text=expanded)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _extract_query(self, prompt: str) -> str:
        marker = 'Query: "'
        if marker in prompt:
            rest = prompt.split(marker, 1)[1]
            return rest.split('"')[0].strip()
        return prompt

    def _expand(self, query: str) -> str:
        lower = query.lower()
        additions = []
        for pattern, expansion in self._EXPANSIONS.items():
            # Support both plain substring and regex patterns (e.g. "find.*relevant")
            if ".*" in pattern or "(" in pattern:
                if re.search(pattern, lower):
                    additions.append(expansion)
            elif pattern in lower:
                additions.append(expansion)
        if additions:
            return f"{query} — covering: {'; '.join(additions)}"
        return query


# ---------------------------------------------------------------------------
# Orchestration wrapper
# ---------------------------------------------------------------------------

class QueryExpander:
    """
    Rewrites a raw user query into a richer, embedding-friendly form before
    semantic search (Strategy B).

    Wraps any object that exposes .generate_content(prompt) → response.text,
    making it trivial to swap MockGenerativeModel for the real Gemini model.
    """

    _PROMPT_TEMPLATE = (
        "You are a search-query optimiser for a technical knowledge base.\n"
        "Rewrite the following query to maximise semantic recall by adding "
        "relevant technical synonyms, related concepts, and domain vocabulary.\n"
        "Return only the rewritten query — no explanation.\n\n"
        'Query: "{query}"'
    )

    def __init__(self, model: MockGenerativeModel | None = None) -> None:
        self._model = model or MockGenerativeModel()

    def expand(self, query: str) -> str:
        """Return an expanded version of *query* suitable for dense retrieval."""
        prompt = self._PROMPT_TEMPLATE.format(query=query)
        response = self._model.generate_content(prompt)
        return response.text
