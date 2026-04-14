# Changelog

All notable changes to DocMind AI will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [0.1.0] - 2025-01-01

### Added

- **Document parsing** -- multi-format ingestion supporting PDF, DOCX, TXT, and Markdown files with page-level metadata and table extraction
- **Chunking engine** -- four strategies (fixed, sentence, recursive, semantic) with configurable chunk size and overlap
- **Embedding engine** -- sentence-transformers integration with `all-MiniLM-L6-v2` (384 dimensions) and model caching
- **Vector store** -- ChromaDB-backed storage with cosine similarity search, document filtering, and collection management
- **RAG pipeline** -- end-to-end retrieve-then-generate pipeline with automatic provider fallback, citation building, and confidence scoring
- **Mock provider** -- extractive Q&A provider using keyword matching, works without any API key
- **Gemini provider** -- Google Gemini 2.0 Flash integration with free-tier support (15 RPM)
- **Streamlit UI** -- dark-themed web interface with 5 tabs (Ask Questions, Documents, Chunk Explorer, History, About)
- **CLI tool** -- `docmind` command with `ingest`, `ask`, `demo`, `list-strategies`, and `list-providers` subcommands
- **Docker support** -- multi-stage Dockerfile and docker-compose for HuggingFace Spaces deployment
- **MkDocs documentation** -- full documentation site with Material theme
- **GitHub templates** -- issue templates (bug report, feature request) and pull request template
- **Test infrastructure** -- pytest setup with unit and integration test directories

[0.1.0]: https://github.com/mekala27-45/docmind-ai/releases/tag/v0.1.0
