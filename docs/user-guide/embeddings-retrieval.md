# Embeddings & Retrieval

DocMind AI converts text chunks into vector embeddings and stores them in ChromaDB for fast similarity search.

---

## Embedding Engine

The `EmbeddingEngine` class wraps [sentence-transformers](https://www.sbert.net/) to generate dense vector representations of text.

### Default Model

| Property | Value |
|----------|-------|
| Model | `all-MiniLM-L6-v2` |
| Dimensions | 384 |
| Max sequence length | 256 tokens |
| Batch size | 64 |
| Normalization | L2-normalized |

### Supported Models

| Model Name | Dimensions | Notes |
|------------|-----------|-------|
| `all-MiniLM-L6-v2` | 384 | Default. Fast, good quality. |
| `all-mpnet-base-v2` | 768 | Higher quality, slower. |

### Usage

```python
from docmind_ai.embeddings.engine import EmbeddingEngine

engine = EmbeddingEngine(model_name="all-MiniLM-L6-v2", batch_size=64)

# Embed multiple texts
texts = ["First chunk of text.", "Second chunk of text."]
embeddings = engine.embed_texts(texts)
# Returns: list of list[float], each with 384 dimensions

# Embed a single query
query_embedding = engine.embed_query("What is machine learning?")

# Compute similarity between two embeddings
score = engine.similarity(embeddings[0], query_embedding)
print(f"Similarity: {score:.4f}")  # 0.0 to 1.0
```

### Model Caching

The embedding model is loaded lazily on first use and cached globally. Subsequent `EmbeddingEngine` instances with the same model name reuse the cached model, avoiding redundant memory allocation.

---

## Vector Store

The `VectorStore` class manages a ChromaDB collection for storing, searching, and deleting document chunks.

### Initialization

```python
from docmind_ai.retrieval.vector_store import VectorStore
from docmind_ai.embeddings.engine import EmbeddingEngine

engine = EmbeddingEngine()

# In-memory store (default)
store = VectorStore(embedding_engine=engine)

# Persistent store (data survives restarts)
store = VectorStore(
    embedding_engine=engine,
    collection_name="my_docs",
    persist_dir="./data/chroma_db",
)
```

### Adding Chunks

```python
from docmind_ai.chunking.router import chunk_document

chunks = chunk_document(doc, strategy="recursive")
count = store.add_chunks(chunks)
print(f"Indexed {count} chunks")
```

Each chunk is stored with its text, embedding vector, and metadata (document ID, filename, page number, section, chunk index, strategy).

ChromaDB uses **upsert** semantics: if a chunk ID already exists, it is updated rather than duplicated.

### Similarity Search

```python
results = store.search(
    query="What are the main results?",
    top_k=5,
    min_score=0.3,
    doc_filter="report.pdf",  # optional: restrict to one document
)

for rc in results:
    print(f"[{rc.rank}] Score: {rc.score:.4f}")
    print(f"    File: {rc.chunk.doc_filename}, Page: {rc.chunk.page_number}")
    print(f"    Text: {rc.chunk.text[:100]}...")
```

**How search works:**

1. The query is embedded using the same `EmbeddingEngine`
2. ChromaDB performs approximate nearest-neighbor search using HNSW with cosine distance
3. L2 distances are converted to similarity scores: `score = max(0, 1 - distance / 2)`
4. Results below `min_score` are filtered out
5. Each result is returned as a `RetrievedChunk` with the chunk, score, and rank

### Collection Management

```python
# Get collection statistics
stats = store.get_stats()
print(f"Total chunks: {stats.total_chunks}")

# Delete all chunks for a document
store.delete_document(doc_id="abc12345")

# Clear the entire collection
store.clear()
```

---

## Relevance Scoring

ChromaDB returns L2 (Euclidean) distances by default. DocMind AI converts these to a 0--1 similarity score:

```
similarity = max(0.0, 1.0 - distance / 2.0)
```

Since embeddings are L2-normalized, this produces values between 0 (no similarity) and 1 (identical).

### Confidence Thresholds

The `RAGPipeline` uses retrieval scores to calculate answer confidence:

| Threshold | Level | Meaning |
|-----------|-------|---------|
| >= 0.75 | High | Strong match in the source documents |
| >= 0.50 | Medium | Moderate match, answer may be partial |
| < 0.50 | Low | Weak match, answer quality uncertain |

Confidence is computed as a weighted average: **60% top score + 40% average score** across all retrieved chunks.

---

## Data Models

### `RetrievedChunk`

| Field | Type | Description |
|-------|------|-------------|
| `chunk` | `Chunk` | The matched chunk with full metadata |
| `score` | `float` | Similarity score (0 to 1) |
| `rank` | `int` | Position in results (1-based) |

### `CollectionStats`

| Field | Type | Description |
|-------|------|-------------|
| `total_documents` | `int` | Number of distinct documents |
| `total_chunks` | `int` | Total chunks in the collection |
| `total_pages` | `int` | Total pages across all documents |
| `total_words` | `int` | Total words across all documents |
| `avg_chunk_size` | `float` | Average chunk character count |
| `file_types` | `dict[str, int]` | Count of documents by file type |
