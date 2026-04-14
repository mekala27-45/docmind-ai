# Getting Started

This guide walks you through installing DocMind AI and running your first document Q&A session.

---

## Installation

### From PyPI

```bash
pip install docmind-ai
```

To include the Streamlit UI and Gemini provider:

```bash
pip install "docmind-ai[all]"
```

### From Source

```bash
git clone https://github.com/mekala27-45/docmind-ai.git
cd docmind-ai
pip install -e ".[all,dev]"
```

### Docker

```bash
docker build -t docmind-ai .
docker run -p 7860:7860 docmind-ai
```

Or using Docker Compose:

```bash
docker compose up
```

The Streamlit app will be available at `http://localhost:7860`.

---

## Quick Start

### Python API

```python
from docmind_ai.parsing.router import parse_file
from docmind_ai.chunking.router import chunk_document
from docmind_ai.embeddings.engine import EmbeddingEngine
from docmind_ai.retrieval.vector_store import VectorStore
from docmind_ai.ai.rag_pipeline import RAGPipeline

# 1. Parse a document
doc = parse_file("report.pdf")
print(f"Parsed {doc.meta.filename}: {doc.meta.word_count} words")

# 2. Chunk the document
chunks = chunk_document(doc, strategy="recursive", chunk_size=512)
print(f"Created {len(chunks)} chunks")

# 3. Embed and store
engine = EmbeddingEngine()
store = VectorStore(embedding_engine=engine)
store.add_chunks(chunks)

# 4. Ask a question
pipeline = RAGPipeline(store)
answer = pipeline.ask("What are the main findings?")

print(answer.answer_text)
print(f"Confidence: {answer.confidence:.0%}")
for citation in answer.citations:
    print(f"  - {citation.doc_filename} p.{citation.page_number}")
```

### CLI

```bash
# Index a document
docmind ingest report.pdf

# Ask a question
docmind ask report.pdf "What are the key conclusions?"

# List available chunking strategies
docmind list-strategies

# List AI providers
docmind list-providers

# Launch the demo
docmind demo
```

### Streamlit UI

```bash
# Install with the streamlit extra
pip install "docmind-ai[streamlit]"

# Run the app
streamlit run app/streamlit_app.py
```

The web interface provides five tabs:

1. **Ask Questions** -- chat with your documents
2. **Documents** -- view uploaded files and metadata
3. **Chunk Explorer** -- browse generated chunks
4. **History** -- review past questions and answers
5. **About** -- architecture overview and tech stack

---

## Configuration

DocMind AI uses sensible defaults that work out of the box. You can override settings through environment variables prefixed with `DOCMIND_`:

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | *(empty)* | Google Gemini API key. When absent, the mock provider is used. |
| `DOCMIND_DEMO_MODE` | `false` | Force demo mode (mock provider only). |

All configuration classes live in `docmind_ai.core.config` and can be modified programmatically:

```python
from docmind_ai.core.config import AppConfig

config = AppConfig()
config.chunking.strategy = "semantic"
config.chunking.chunk_size = 1024
config.retrieval.top_k = 10
```

---

## Next Steps

- [Document Parsing](user-guide/document-parsing.md) -- supported formats and extraction details
- [Chunking Strategies](user-guide/chunking-strategies.md) -- choosing the right strategy
- [AI Providers](user-guide/ai-providers.md) -- Gemini vs. Mock provider
- [CLI Reference](cli-reference.md) -- full command listing
