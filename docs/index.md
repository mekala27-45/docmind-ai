# DocMind AI

**Intelligent Document Q&A powered by Retrieval Augmented Generation**

DocMind AI lets you upload documents, ask questions in plain English, and receive accurate answers backed by source citations. It combines modern NLP techniques -- text extraction, intelligent chunking, vector embeddings, and generative AI -- into a single, easy-to-use pipeline.

---

## Key Features

- **Multi-format ingestion** -- PDF, DOCX, TXT, and Markdown files with page-level metadata
- **4 chunking strategies** -- Fixed, Sentence, Recursive, and Semantic splitting
- **Vector embeddings** -- sentence-transformers (`all-MiniLM-L6-v2`, 384 dimensions)
- **ChromaDB vector store** -- fast cosine similarity search
- **Dual AI providers** -- Google Gemini (free tier) and a zero-cost Mock extractive provider
- **Citations & confidence** -- every answer links back to source pages and shows a confidence score
- **Chat interface** -- Streamlit dark-themed UI with 5 interactive tabs
- **CLI tool** -- `docmind ingest`, `ask`, `demo`, `list-strategies`, `list-providers`
- **Docker-ready** -- one-command deployment to HuggingFace Spaces

---

## Architecture

The RAG pipeline flows through seven stages:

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

| Stage | Component | Description |
|-------|-----------|-------------|
| **Parse** | `parsing.router` | Extract text, tables, headings from PDF / DOCX / TXT / MD |
| **Chunk** | `chunking.router` | Split into pieces using one of 4 strategies |
| **Embed** | `EmbeddingEngine` | Generate 384-dim vectors with sentence-transformers |
| **Store** | `VectorStore` | Upsert embeddings into ChromaDB |
| **Retrieve** | `VectorStore.search` | Cosine similarity top-k retrieval |
| **Generate** | `RAGPipeline.ask` | AI provider produces an answer from context |
| **Answer** | `Answer` model | Text + citations + confidence + timing metadata |

---

## Quick Links

| Resource | Link |
|----------|------|
| Getting Started | [Installation & first steps](getting-started.md) |
| User Guide | [Document Parsing](user-guide/document-parsing.md) / [Chunking](user-guide/chunking-strategies.md) / [Embeddings](user-guide/embeddings-retrieval.md) / [AI Providers](user-guide/ai-providers.md) |
| CLI Reference | [All CLI commands](cli-reference.md) |
| API Reference | [Python API docs](api-reference.md) |
| Live Demo | [HuggingFace Space](https://huggingface.co/spaces/mekalaajayk/docmind-ai) |
| Source Code | [GitHub](https://github.com/mekala27-45/docmind-ai) |

---

## License

DocMind AI is released under the [MIT License](https://github.com/mekala27-45/docmind-ai/blob/main/LICENSE).

Built by **Mekala Ajay**.
