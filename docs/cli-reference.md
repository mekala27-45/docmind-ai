# CLI Reference

DocMind AI provides a command-line interface through the `docmind` command, built with [Click](https://click.palletsprojects.com/) and [Rich](https://rich.readthedocs.io/) for formatted terminal output.

---

## Installation

The CLI is installed with the package. Install from a clone of the repo:

```bash
git clone https://github.com/mekala27-45/docmind-ai.git
cd docmind-ai
pip install -e .
docmind --version
```

---

## Commands

### `docmind ingest`

Parse and index a document into the vector store.

```bash
docmind ingest <FILE_PATH>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `FILE_PATH` | Path to the document (`.pdf`, `.docx`, `.txt`, `.md`) |

**What it does:**

1. Parses the document (extracting text, pages, sections)
2. Chunks the document using the recursive strategy (512 chars, 50 overlap)
3. Generates embeddings with sentence-transformers
4. Indexes chunks into an in-memory ChromaDB collection

**Example:**

```bash
$ docmind ingest report.pdf
Parsed: report.pdf
  Pages: 12
  Words: 4,523
  Chunks: 34
Document indexed successfully!
```

---

### `docmind ask`

Ask a question about a document and receive an answer with citations.

```bash
docmind ask <FILE_PATH> <QUESTION>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `FILE_PATH` | Path to the document to query |
| `QUESTION` | Your question (wrap in quotes if it contains spaces) |

**What it does:**

1. Parses and indexes the document (same as `ingest`)
2. Runs the RAG pipeline: retrieve relevant chunks, generate an answer
3. Displays the answer in a styled panel
4. Shows citations with filenames and page numbers
5. Reports confidence score, response time, and chunk count

**Example:**

```bash
$ docmind ask report.pdf "What are the main findings?"
+------------------------------------------------------+
| What are the main findings?                          |
|------------------------------------------------------|
| Based on the documents: The study found that         |
| machine learning models outperformed traditional     |
| methods by 23% on the benchmark dataset...           |
+------------------------------------------------------+

Citations:
  - report.pdf (p. 5)
  - report.pdf (p. 8)

Confidence: 78% | Time: 342ms | Chunks: 5
```

---

### `docmind demo`

Launch the demo mode with instructions for running the full Streamlit application.

```bash
docmind demo
```

**Example:**

```bash
$ docmind demo
+------------------------------------------------------+
| DocMind AI Demo                                      |
|                                                      |
| Run the Streamlit app for the full experience:       |
| streamlit run app/streamlit_app.py                   |
+------------------------------------------------------+
```

---

### `docmind list-strategies`

Display all available chunking strategies.

```bash
docmind list-strategies
```

**Example:**

```bash
$ docmind list-strategies
       Chunking Strategies
+-----------+------------------------------------------+
| Strategy  | Description                              |
+-----------+------------------------------------------+
| fixed     | Fixed-size character chunks with overlap  |
| sentence  | Group sentences up to chunk size          |
| recursive | Split by paragraphs -> sentences -> fixed |
| semantic  | Group sentences by topic similarity       |
+-----------+------------------------------------------+
```

---

### `docmind list-providers`

Display all available AI providers and their status.

```bash
docmind list-providers
```

**Example:**

```bash
$ docmind list-providers
           AI Providers
+--------------+-----------+-------------------+
| Provider     | Available | Cost              |
+--------------+-----------+-------------------+
| Gemini Flash | No        | Free tier (15 RPM)|
| Mock Provider| Yes       | Free (extractive) |
+--------------+-----------+-------------------+
```

!!! note
    The Gemini provider shows "Yes" only when the `GEMINI_API_KEY` environment variable is set.

---

### `docmind --version`

Print the installed version.

```bash
$ docmind --version
docmind, version 0.1.0
```

### `docmind --help`

Print help for any command.

```bash
$ docmind --help
$ docmind ingest --help
$ docmind ask --help
```

---

## Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success |
| `1` | General error (parsing failure, unsupported format, etc.) |
| `2` | Invalid usage (missing arguments) |

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `GEMINI_API_KEY` | Google Gemini API key. Enables the Gemini provider. |
| `DOCMIND_DEMO_MODE` | Set to `true` to force demo mode (mock provider only). |
