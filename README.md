<div align="center">

# DocMind AI

**Intelligent Document Q&A powered by RAG**

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/mekala27-45/docmind-ai/blob/main/LICENSE)
[![CI](https://github.com/mekala27-45/docmind-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/mekala27-45/docmind-ai/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/badge/docs-mkdocs-blue.svg)](https://mekala27-45.github.io/docmind-ai/)
[![HuggingFace Space](https://img.shields.io/badge/%F0%9F%A4%97-HuggingFace%20Space-yellow.svg)](https://huggingface.co/spaces/mekalaajayk/docmind-ai)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://docs.astral.sh/ruff/)

Upload documents. Ask questions. Get answers with citations.

[Live Demo](https://huggingface.co/spaces/mekalaajayk/docmind-ai) |
[Documentation](https://mekala27-45.github.io/docmind-ai/)

</div>

---

## Features

- **Multi-format document ingestion** -- Upload PDF, DOCX, TXT, and Markdown files with automatic text extraction, page numbers, and section detection
- **4 chunking strategies** -- Fixed-size, Sentence-based, Recursive hierarchical, and Semantic topic-aware splitting
- **Vector embeddings** -- sentence-transformers (`all-MiniLM-L6-v2`, 384 dimensions) with model caching
- **ChromaDB vector store** -- Fast cosine similarity search with document filtering
- **Dual AI providers** -- Google Gemini 2.0 Flash (free tier) and a zero-cost Mock extractive provider that needs no API key
- **Citations & confidence scores** -- Every answer links back to source pages with a confidence rating
- **Chat interface** -- Dark-themed Streamlit UI with 5 tabs (Ask Questions, Documents, Chunk Explorer, History, About)
- **CLI tool** -- `docmind ingest`, `ask`, `demo`, `list-strategies`, `list-providers`
- **Docker-ready** -- One-command deployment to HuggingFace Spaces

---

## Architecture

```mermaid
flowchart LR
    A["Document"] --> B["Parse"]
    B --> C["Chunk"]
    C --> D["Embed"]
    D --> E["Store"]
    E --> F["Retrieve"]
    F --> G["Generate"]
    G --> H["Answer"]

    style A fill:#6366F1,color:#fff
    style B fill:#6366F1,color:#fff
    style C fill:#8B5CF6,color:#fff
    style D fill:#8B5CF6,color:#fff
    style E fill:#A855F7,color:#fff
    style F fill:#A855F7,color:#fff
    style G fill:#EC4899,color:#fff
    style H fill:#EC4899,color:#fff
```

| Stage | What happens |
|-------|-------------|
| **Parse** | Extract text, tables, and headings from PDF / DOCX / TXT / Markdown |
| **Chunk** | Split into pieces using one of 4 strategies (default: recursive) |
| **Embed** | Generate 384-dim vectors with sentence-transformers |
| **Store** | Upsert embeddings into ChromaDB |
| **Retrieve** | Cosine similarity top-k retrieval |
| **Generate** | AI provider produces an answer from context (with fallback) |
| **Answer** | Structured response with citations, confidence, and timing |

---

## Screenshots

<div align="center">

| Ask Questions | Chunk Explorer |
|:---:|:---:|
| ![Ask Questions Tab](https://via.placeholder.com/400x250?text=Ask+Questions+Tab) | ![Chunk Explorer Tab](https://via.placeholder.com/400x250?text=Chunk+Explorer+Tab) |

| Documents | History |
|:---:|:---:|
| ![Documents Tab](https://via.placeholder.com/400x250?text=Documents+Tab) | ![History Tab](https://via.placeholder.com/400x250?text=History+Tab) |

</div>

---

## Quick Start

### Install

DocMind AI is not published on PyPI yet, so install it from source:

```bash
git clone https://github.com/mekala27-45/docmind-ai.git
cd docmind-ai
pip install -e .
```

With all extras (Streamlit UI + Gemini provider):

```bash
pip install -e ".[all]"
```

### Python API

```python
from docmind_ai.parsing.router import parse_file
from docmind_ai.chunking.router import chunk_document
from docmind_ai.embeddings.engine import EmbeddingEngine
from docmind_ai.retrieval.vector_store import VectorStore
from docmind_ai.ai.rag_pipeline import RAGPipeline

# Parse, chunk, embed, store
doc = parse_file("report.pdf")
chunks = chunk_document(doc, strategy="recursive")
engine = EmbeddingEngine()
store = VectorStore(embedding_engine=engine)
store.add_chunks(chunks)

# Ask a question
pipeline = RAGPipeline(store)
answer = pipeline.ask("What are the key findings?")

print(answer.answer_text)
print(f"Confidence: {answer.confidence:.0%}")
for c in answer.citations:
    print(f"  - {c.doc_filename} p.{c.page_number}")
```

### CLI

```bash
docmind ingest report.pdf
docmind ask report.pdf "What are the main conclusions?"
docmind list-strategies
docmind list-providers
```

### Streamlit UI

```bash
streamlit run app/streamlit_app.py
```

### Docker

```bash
docker build -t docmind-ai .
docker run -p 7860:7860 docmind-ai
```

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Embeddings | [sentence-transformers](https://www.sbert.net/) (`all-MiniLM-L6-v2`) |
| Vector Store | [ChromaDB](https://www.trychroma.com/) |
| AI Provider | [Google Gemini](https://ai.google.dev/) / Mock Extractive |
| PDF Parsing | [pdfplumber](https://github.com/jsvine/pdfplumber) |
| DOCX Parsing | [python-docx](https://python-docx.readthedocs.io/) |
| Web UI | [Streamlit](https://streamlit.io/) |
| CLI | [Click](https://click.palletsprojects.com/) + [Rich](https://rich.readthedocs.io/) |
| Data Models | [Pydantic](https://docs.pydantic.dev/) v2 |
| Config | [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) |
| Linting | [Ruff](https://docs.astral.sh/ruff/) |
| Testing | [pytest](https://docs.pytest.org/) |
| Docs | [MkDocs Material](https://squidfundamentals.com/mkdocs-material/) |
| Deployment | Docker + HuggingFace Spaces |

---

## Project Structure

```
docmind-ai/
├── app/
│   └── streamlit_app.py          # Streamlit web interface
├── src/docmind_ai/
│   ├── ai/                        # AI providers & RAG pipeline
│   │   ├── base.py                # BaseProvider ABC
│   │   ├── gemini_provider.py     # Google Gemini integration
│   │   ├── mock_provider.py       # Zero-cost extractive provider
│   │   └── rag_pipeline.py        # Retrieve-then-generate pipeline
│   ├── chunking/                  # 4 chunking strategies
│   │   ├── fixed.py               # Fixed-size windows
│   │   ├── sentence.py            # Sentence grouping
│   │   ├── recursive.py           # Hierarchical splitting
│   │   ├── semantic.py            # Topic-based grouping
│   │   └── router.py              # Strategy dispatcher
│   ├── core/                      # Models, config, exceptions
│   ├── embeddings/engine.py       # sentence-transformers wrapper
│   ├── parsing/                   # PDF, DOCX, TXT, MD parsers
│   ├── retrieval/vector_store.py  # ChromaDB vector store
│   ├── utils/                     # Text processing utilities
│   └── cli.py                     # Click CLI
├── tests/                         # Unit & integration tests
├── data/                          # Sample documents
├── docs/                          # MkDocs documentation source
├── Dockerfile                     # Multi-stage Docker build
├── docker-compose.yml
├── pyproject.toml                 # Project metadata & dependencies
└── mkdocs.yml                     # Docs configuration
```

---

## Documentation

Full documentation is available at **[mekala27-45.github.io/docmind-ai](https://mekala27-45.github.io/docmind-ai/)**.

- [Getting Started](https://mekala27-45.github.io/docmind-ai/getting-started/) -- Installation and quick start
- [User Guide](https://mekala27-45.github.io/docmind-ai/user-guide/document-parsing/) -- Document parsing, chunking, embeddings, AI providers
- [CLI Reference](https://mekala27-45.github.io/docmind-ai/cli-reference/) -- All CLI commands
- [API Reference](https://mekala27-45.github.io/docmind-ai/api-reference/) -- Python API docs

---

## Live Demo

Try DocMind AI without installing anything:

**[huggingface.co/spaces/mekalaajayk/docmind-ai](https://huggingface.co/spaces/mekalaajayk/docmind-ai)**

The demo runs in mock mode (extractive answers) so no API key is needed.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup, testing, code style, and the PR process.

```bash
# Development install
git clone https://github.com/mekala27-45/docmind-ai.git
cd docmind-ai
pip install -e ".[all,dev]"
pre-commit install

# Run tests
pytest

# Lint
ruff check src/ tests/ app/
```

---

## License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

Built by **[Mekala Ajay](https://github.com/mekala27-45)**

</div>
