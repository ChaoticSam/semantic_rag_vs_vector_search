# Semantic RAG vs Vector Search

A local **Retrieval-Augmented Generation (RAG)** pipeline that compares two retrieval strategies side-by-side, built as a Senior Gen AI Engineering assessment focusing on embeddings, vector databases, and benchmarking.

---

## Project Structure

```
.
├── src/
│   ├── embeddings.py        # EmbeddingService + MockTextEmbeddingModel (sentence-transformers)
│   ├── vector_store.py      # FAISSVectorStore — cosine similarity via IndexFlatIP
│   ├── query_expansion.py   # MockGenerativeModel + QueryExpander
│   ├── retrieval.py         # RAGPipeline — Strategy A and Strategy B
│   └── data/
│       └── corpus.py        # 10 technical paragraphs (cloud-native distributed platform)
├── tests/
│   ├── test_embeddings.py
│   ├── test_vector_store.py
│   └── test_retrieval.py
├── benchmark.py             # Runs comparison; writes JSON + markdown
├── retrieval_benchmark.md   # Dev evidence: Strategy A vs B output
├── benchmark_results.json   # Machine-readable benchmark output
└── requirements.txt
```

---

## Quick Start

```bash
# 1. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the benchmark (generates retrieval_benchmark.md + benchmark_results.json)
python benchmark.py

# 4. Run the test suite
pytest tests/ -v
```

---

## Retrieval Strategies

### Strategy A — Raw Vector Search

```
user query ──► EmbeddingService.embed_one() ──► FAISSVectorStore.search() ──► top-k chunks
```

The query is embedded as-is and compared against indexed document vectors using cosine similarity. This is the baseline — no query transformation.

### Strategy B — AI-Enhanced Retrieval

```
user query ──► QueryExpander.expand() ──► EmbeddingService.embed_one()
           ──► FAISSVectorStore.search() ──► top-k chunks
```

Before embedding, `QueryExpander` passes the query through a `MockGenerativeModel` (simulating Gemini) that rewrites it into a richer, embedding-friendly form by appending technical synonyms and related domain vocabulary. The expanded query vector captures a broader semantic neighbourhood, improving recall for technical queries.

---

## Similarity Metric: Cosine vs Euclidean

### Why Cosine Similarity

This pipeline uses **cosine similarity** for all vector comparisons, implemented via inner product on L2-normalised vectors (`faiss.IndexFlatIP`).

Cosine similarity was selected because semantic embedding models primarily encode meaning through vector orientation rather than vector magnitude. In semantic retrieval systems, two embeddings representing similar concepts may have different magnitudes but still point in similar directions within vector space. Cosine similarity captures this directional relationship effectively, making it more suitable for semantic search and Retrieval-Augmented Generation pipelines compared to Euclidean distance, which is sensitive to vector magnitude differences.

| Property | Cosine Similarity | Euclidean Distance |
|---|---|---|
| Measures | Angular distance (direction) | Absolute spatial distance (magnitude + direction) |
| Sensitive to text length | No — normalisation removes magnitude | Yes — longer texts produce larger-magnitude vectors |
| Typical range | −1 to +1 | 0 to ∞ |
| Best for | Semantic text retrieval | Geometric / image embeddings |

**The core reason:** Two documents on the same topic produce embedding vectors that *point in the same direction* in high-dimensional space, regardless of document length. Cosine similarity captures this directional alignment correctly. Euclidean distance conflates direction with magnitude — a long document and a short document about the same topic can appear dissimilar simply because of their different vector magnitudes.

With `sentence-transformers` (and Vertex AI `textembedding-gecko`), embeddings are already L2-normalised, making `IndexFlatIP` (inner product) mathematically equivalent to cosine similarity with zero extra computation cost.

---

## Mocking the GCP SDK

The codebase is structured for dependency injection so GCP SDK classes can be substituted in tests without patching globals:

```python
# Production (Vertex AI)
from vertexai.language_models import TextEmbeddingModel
model = TextEmbeddingModel.from_pretrained("textembedding-gecko@003")
service = EmbeddingService(model=model)

# Local / test
service = EmbeddingService()          # uses MockTextEmbeddingModel by default
service = EmbeddingService(model=mock_model)   # inject any MagicMock
```

```python
# Production (Gemini)
from vertexai.generative_models import GenerativeModel
model = GenerativeModel("gemini-1.5-pro")
expander = QueryExpander(model=model)

# Local / test
expander = QueryExpander()            # uses MockGenerativeModel by default
expander = QueryExpander(model=mock_gemini)    # inject any MagicMock
```

Both `MockTextEmbeddingModel` and `MockGenerativeModel` expose the exact same public API surface as their Vertex AI counterparts (`.get_embeddings()` and `.generate_content()` respectively), so `unittest.mock.patch` targets work identically in tests.

---

## Migrating to Vertex AI Vector Search (Matching Engine)

The local `FAISSVectorStore` can be replaced with Vertex AI Vector Search by following these steps:

### 1. Generate and export embeddings

```python
from src.embeddings import EmbeddingService
from src.data.corpus import TECHNICAL_CORPUS
import json

service = EmbeddingService()
embeddings = service.embed(TECHNICAL_CORPUS)

# Format for Vertex AI bulk import: JSON Lines
with open("embeddings.jsonl", "w") as f:
    for i, (text, vec) in enumerate(zip(TECHNICAL_CORPUS, embeddings)):
        f.write(json.dumps({"id": str(i), "embedding": vec.tolist()}) + "\n")
```

### 2. Create a Vertex AI Vector Search Index

```python
import vertexai
from google.cloud import aiplatform

vertexai.init(project="YOUR_PROJECT", location="us-central1")

index = aiplatform.MatchingEngineIndex.create_tree_ah_index(
    display_name="rag-demo-index",
    contents_delta_uri="gs://YOUR_BUCKET/embeddings/",
    dimensions=384,                          # all-MiniLM-L6-v2 dimension
    approximate_neighbors_count=10,
    distance_measure_type="DOT_PRODUCT_DISTANCE",   # cosine on normalised vectors
)
```

### 3. Deploy the index to an endpoint

```python
index_endpoint = aiplatform.MatchingEngineIndexEndpoint.create(
    display_name="rag-demo-endpoint",
    public_endpoint_enabled=True,
)
index_endpoint.deploy_index(index=index, deployed_index_id="rag_demo")
```

### 4. Swap `FAISSVectorStore` for the Matching Engine client

```python
# Replace FAISSVectorStore.search() with:
def search_vertex(query_vector, k=3):
    response = index_endpoint.find_neighbors(
        deployed_index_id="rag_demo",
        queries=[query_vector.tolist()],
        num_neighbors=k,
    )
    return response[0]   # list of MatchNeighbor objects
```

### 5. Replace the local embedding model

```python
from vertexai.language_models import TextEmbeddingModel
vertex_model = TextEmbeddingModel.from_pretrained("textembedding-gecko@003")
service = EmbeddingService(model=vertex_model)    # zero other code changes
```

### Migration summary

| Component | Local (this repo) | Vertex AI Production |
|---|---|---|
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` | `textembedding-gecko@003` |
| Vector store | `faiss.IndexFlatIP` | Vertex AI Vector Search (Matching Engine) |
| Query expansion | `MockGenerativeModel` | `vertexai.GenerativeModel("gemini-1.5-pro")` |
| Similarity metric | Cosine (inner product on normalised vecs) | `DOT_PRODUCT_DISTANCE` (equivalent) |

The `EmbeddingService` and `QueryExpander` constructors accept injected models, so no core retrieval logic changes during migration — only the instantiation at the entry point changes.

---

## Running Tests

```bash
pytest tests/ -v
```

Key test scenarios covered:
- Unit-norm guarantee on all embedding vectors
- Cosine similarity correctness (identical direction → score = 1.0, orthogonal → score ≈ 0)
- Strategy A never calls the query expander
- Strategy B passes the expanded query (not the original) to the embedder
- GCP SDK mocking via `EmbeddingService(model=mock)` and `QueryExpander(model=mock)`
- `MockGenerativeModel.generate_content()` interface compatibility with Vertex AI
