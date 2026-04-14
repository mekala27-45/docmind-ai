# API Reference

This page documents the core Python classes and functions in DocMind AI.

---

## Document Models

### `ParsedDocument`

::: docmind_ai.core.models.ParsedDocument

A fully parsed document with text blocks and metadata.

```python
from docmind_ai.core.models import ParsedDocument

doc: ParsedDocument
doc.meta          # DocumentMeta
doc.blocks        # list[TextBlock]
doc.full_text     # str
doc.is_empty      # bool (property)
```

| Field | Type | Description |
|-------|------|-------------|
| `meta` | `DocumentMeta` | File metadata (name, type, page count, word count, etc.) |
| `blocks` | `list[TextBlock]` | Extracted text blocks with page/section info |
| `full_text` | `str` | Concatenated plain text |
| `is_empty` | `bool` | `True` if `full_text` is empty or whitespace |

---

### `Chunk`

::: docmind_ai.core.models.Chunk

A chunk of text ready for embedding and retrieval.

```python
from docmind_ai.core.models import Chunk

chunk = Chunk(
    text="Some text content...",
    doc_id="abc123",
    doc_filename="report.pdf",
    page_number=5,
    section="Introduction",
    chunk_index=0,
    strategy="recursive",
)
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `id` | `str` | auto UUID | Unique chunk identifier |
| `text` | `str` | required | Chunk text content |
| `doc_id` | `str` | required | Parent document ID |
| `doc_filename` | `str` | `""` | Source filename |
| `page_number` | `int \| None` | `None` | Source page |
| `section` | `str \| None` | `None` | Source section heading |
| `chunk_index` | `int` | `0` | Position within the document |
| `char_count` | `int` | auto | Character count (auto-computed from text) |
| `token_count` | `int` | `0` | Token count (if computed) |
| `strategy` | `str` | `"fixed"` | Chunking strategy used |

---

### `Answer`

::: docmind_ai.core.models.Answer

A complete answer to a user question, with citations and metadata.

```python
from docmind_ai.core.models import Answer

answer: Answer
answer.question           # str
answer.answer_text        # str
answer.citations          # list[Citation]
answer.confidence         # float (0.0 to 1.0)
answer.model_used         # str
answer.retrieval_time_ms  # float
answer.generation_time_ms # float
answer.chunks_retrieved   # int
answer.total_time_ms      # float (property: retrieval + generation)
answer.timestamp          # datetime (UTC)
```

---

### `Citation`

::: docmind_ai.core.models.Citation

A citation linking an answer to a source chunk.

| Field | Type | Description |
|-------|------|-------------|
| `doc_filename` | `str` | Source document filename |
| `page_number` | `int \| None` | Source page number |
| `section` | `str \| None` | Source section heading |
| `text_snippet` | `str` | Excerpt from the source (max 150 chars) |
| `relevance_score` | `float` | Retrieval similarity score |

---

### `RetrievedChunk`

::: docmind_ai.core.models.RetrievedChunk

A chunk returned from similarity search with its score and rank.

| Field | Type | Description |
|-------|------|-------------|
| `chunk` | `Chunk` | The matched chunk |
| `score` | `float` | Similarity score (0 to 1) |
| `rank` | `int` | Position in results (1-based) |

---

## Parsing

### `parse_file()`

```python
from docmind_ai.parsing.router import parse_file

def parse_file(file_path: str | Path) -> ParsedDocument:
    """Parse a file by detecting its type from the extension."""
```

Supported extensions: `.pdf`, `.docx`, `.txt`, `.md`.

Raises `UnsupportedFormatError` for unknown extensions, `ParsingError` on failure.

### `parse_bytes()`

```python
from docmind_ai.parsing.router import parse_bytes

def parse_bytes(data: bytes, filename: str) -> ParsedDocument:
    """Parse file from bytes (e.g., Streamlit file uploader)."""
```

---

## Chunking

### `chunk_document()`

```python
from docmind_ai.chunking.router import chunk_document

def chunk_document(
    document: ParsedDocument,
    strategy: str = "recursive",
    chunk_size: int = 512,
    chunk_overlap: int = 50,
    **kwargs,
) -> list[Chunk]:
    """Chunk a document using the specified strategy.
    Chunks smaller than 30 characters are filtered out."""
```

### `get_chunker()`

```python
from docmind_ai.chunking.router import get_chunker

def get_chunker(
    strategy: str = "recursive",
    chunk_size: int = 512,
    chunk_overlap: int = 50,
    **kwargs,
) -> BaseChunker:
    """Get a chunker instance by strategy name."""
```

### `list_strategies()`

```python
from docmind_ai.chunking.router import list_strategies

def list_strategies() -> list[str]:
    """Returns: ['fixed', 'sentence', 'recursive', 'semantic']"""
```

---

## Embeddings

### `EmbeddingEngine`

```python
from docmind_ai.embeddings.engine import EmbeddingEngine

class EmbeddingEngine:
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        batch_size: int = 64,
    ): ...

    @property
    def dimension(self) -> int:
        """Embedding dimension (384 for MiniLM, 768 for mpnet)."""

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a batch of texts."""

    def embed_query(self, query: str) -> list[float]:
        """Generate embedding for a single query string."""

    def similarity(self, emb_a: list[float], emb_b: list[float]) -> float:
        """Compute cosine similarity between two embeddings."""
```

---

## Vector Store

### `VectorStore`

```python
from docmind_ai.retrieval.vector_store import VectorStore

class VectorStore:
    def __init__(
        self,
        embedding_engine: EmbeddingEngine | None = None,
        collection_name: str = "docmind_docs",
        persist_dir: str | None = None,
    ): ...

    def add_chunks(self, chunks: list[Chunk]) -> int:
        """Add chunks to the store. Returns count added."""

    def search(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.0,
        doc_filter: str | None = None,
    ) -> list[RetrievedChunk]:
        """Search for similar chunks. Returns ranked results."""

    def delete_document(self, doc_id: str) -> None:
        """Delete all chunks for a document."""

    def get_stats(self) -> CollectionStats:
        """Get collection statistics."""

    def clear(self) -> None:
        """Clear all data from the collection."""
```

---

## AI Providers

### `BaseProvider` (Abstract)

```python
from docmind_ai.ai.base import BaseProvider

class BaseProvider(ABC):
    @property
    def name(self) -> str: ...

    def is_available(self) -> bool: ...

    def generate_answer(
        self,
        question: str,
        context_chunks: list[str],
        conversation_history: str = "",
    ) -> str: ...

    def summarize(self, text: str) -> str: ...
```

### `MockProvider`

```python
from docmind_ai.ai.mock_provider import MockProvider

provider = MockProvider()
# Extractive Q&A using keyword matching. Always available.
```

### `GeminiProvider`

```python
from docmind_ai.ai.gemini_provider import GeminiProvider

provider = GeminiProvider(
    api_key: str | None = None,    # defaults to GEMINI_API_KEY env var
    model: str = "gemini-2.0-flash",
    temperature: float = 0.2,
    max_output_tokens: int = 1024,
)
```

---

## RAG Pipeline

### `RAGPipeline`

```python
from docmind_ai.ai.rag_pipeline import RAGPipeline

class RAGPipeline:
    def __init__(
        self,
        vector_store: VectorStore,
        provider: BaseProvider | None = None,  # defaults to MockProvider
        top_k: int = 5,
        min_relevance: float = 0.3,
    ): ...

    def ask(
        self,
        question: str,
        doc_filter: str | None = None,
    ) -> Answer:
        """Ask a question and get an answer with citations.

        Steps:
        1. Retrieve top-k relevant chunks from the vector store
        2. Build context from chunk texts
        3. Generate answer via the AI provider (with fallback)
        4. Build citations from retrieved chunks
        5. Calculate confidence from retrieval scores
        6. Update conversation memory
        """

    def clear_conversation(self) -> None:
        """Reset conversation history."""
```

---

## Exceptions

All exceptions inherit from `DocMindError`:

| Exception | Raised When |
|-----------|-------------|
| `DocMindError` | Base exception |
| `ParsingError` | Document parsing fails |
| `UnsupportedFormatError` | Unknown file extension |
| `ChunkingError` | Chunking fails or unknown strategy |
| `EmbeddingError` | Embedding generation fails |
| `RetrievalError` | Vector search fails |
| `GenerationError` | Answer generation fails |
| `ProviderError` | AI provider error (missing key, API failure) |
| `CollectionError` | ChromaDB collection error |

```python
from docmind_ai.core.exceptions import (
    DocMindError,
    ParsingError,
    UnsupportedFormatError,
    ChunkingError,
    EmbeddingError,
    RetrievalError,
    ProviderError,
)
```
