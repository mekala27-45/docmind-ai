# Contributing

Thank you for your interest in contributing to DocMind AI! This guide covers everything you need to get started.

---

## Development Setup

### Prerequisites

- Python 3.10 or later
- Git

### Clone and Install

```bash
git clone https://github.com/mekala27-45/docmind-ai.git
cd docmind-ai
pip install -e ".[all,dev]"
pre-commit install
```

This installs the package in editable mode with all optional dependencies (Streamlit, Gemini, development tools).

### Project Structure

```
docmind-ai/
├── app/
│   └── streamlit_app.py      # Streamlit web interface
├── src/docmind_ai/
│   ├── ai/                    # AI providers and RAG pipeline
│   │   ├── base.py            # BaseProvider abstract class
│   │   ├── gemini_provider.py # Google Gemini integration
│   │   ├── mock_provider.py   # Extractive mock provider
│   │   └── rag_pipeline.py    # End-to-end RAG orchestration
│   ├── chunking/              # Document chunking strategies
│   │   ├── base.py            # BaseChunker abstract class
│   │   ├── fixed.py           # Fixed-size chunking
│   │   ├── sentence.py        # Sentence-based chunking
│   │   ├── recursive.py       # Recursive hierarchical chunking
│   │   ├── semantic.py        # Semantic topic-based chunking
│   │   └── router.py          # Strategy router
│   ├── core/                  # Core models and config
│   │   ├── config.py          # Pydantic settings
│   │   ├── constants.py       # Project-wide constants
│   │   ├── exceptions.py      # Custom exception hierarchy
│   │   └── models.py          # Pydantic domain models
│   ├── embeddings/
│   │   └── engine.py          # sentence-transformers wrapper
│   ├── parsing/               # Document parsers
│   │   ├── pdf_parser.py      # PDF (pdfplumber)
│   │   ├── docx_parser.py     # DOCX (python-docx)
│   │   ├── text_parser.py     # TXT and Markdown
│   │   └── router.py          # Format detection router
│   ├── retrieval/
│   │   └── vector_store.py    # ChromaDB vector store
│   ├── utils/                 # Shared utilities
│   ├── cli.py                 # Click CLI
│   └── __init__.py            # Version
├── tests/
│   ├── unit/
│   └── integration/
├── data/                      # Sample documents
├── docs/                      # MkDocs documentation source
├── pyproject.toml             # Project metadata and dependencies
└── mkdocs.yml                 # Documentation config
```

---

## Running Tests

```bash
# Run all tests
pytest

# With coverage report
pytest --cov=docmind_ai

# Run only unit tests
pytest tests/unit/

# Run only integration tests
pytest tests/integration/

# Verbose output
pytest -v
```

---

## Code Style

DocMind AI uses [Ruff](https://docs.astral.sh/ruff/) for linting and formatting.

```bash
# Check for lint issues
ruff check src/ tests/ app/

# Auto-fix lint issues
ruff check --fix src/ tests/ app/

# Format code
ruff format src/ tests/ app/
```

### Style Guidelines

- Follow [PEP 8](https://peps.python.org/pep-0008/) conventions
- Maximum line length: 99 characters
- Use type hints for all function signatures
- Write docstrings for all public functions and classes
- Keep functions focused and small

### Pre-commit Hooks

Pre-commit hooks run automatically on `git commit`. To run them manually:

```bash
pre-commit run --all-files
```

---

## Making Changes

### 1. Fork and Branch

```bash
# Fork the repository on GitHub, then:
git clone https://github.com/<your-username>/docmind-ai.git
cd docmind-ai
git checkout -b feature/your-feature-name
```

### 2. Make Your Changes

- Write code following the style guidelines above
- Add or update tests to cover your changes
- Update documentation if your changes affect public APIs

### 3. Test Locally

```bash
pytest
ruff check src/ tests/ app/
```

### 4. Commit

Write clear, descriptive commit messages:

```bash
git add .
git commit -m "feat: add support for EPUB document parsing"
```

### 5. Push and Open a PR

```bash
git push origin feature/your-feature-name
```

Then open a pull request on GitHub. Use the [pull request template](https://github.com/mekala27-45/docmind-ai/blob/main/.github/PULL_REQUEST_TEMPLATE.md) as a guide.

---

## Pull Request Process

1. Ensure all tests pass and lint checks are clean
2. Write a clear PR description explaining the **what** and **why**
3. Link any related issues using `Closes #123` in the PR body
4. Keep PRs focused -- one feature or fix per PR
5. Request a review from a maintainer

---

## Adding a New Chunking Strategy

1. Create a new file in `src/docmind_ai/chunking/`
2. Subclass `BaseChunker` and implement the `chunk()` method
3. Register it in `src/docmind_ai/chunking/router.py` by adding it to the `CHUNKERS` dict
4. Add tests in `tests/unit/`
5. Document it in `docs/user-guide/chunking-strategies.md`

## Adding a New AI Provider

1. Create a new file in `src/docmind_ai/ai/`
2. Subclass `BaseProvider` and implement `generate_answer()` and `summarize()`
3. Update `src/docmind_ai/core/config.py` to list the provider in `get_available_providers()`
4. Add tests in `tests/unit/`
5. Document it in `docs/user-guide/ai-providers.md`

## Adding a New Document Parser

1. Create a new file in `src/docmind_ai/parsing/`
2. Implement `parse_<format>()` and `parse_<format>_bytes()` functions
3. Add the extension to `SUPPORTED_FILE_TYPES` in `src/docmind_ai/core/constants.py`
4. Register the parser in `src/docmind_ai/parsing/router.py`
5. Add tests and update `docs/user-guide/document-parsing.md`

---

## Reporting Bugs

Use the [bug report template](https://github.com/mekala27-45/docmind-ai/issues/new?template=bug_report.md) to file issues. Include:

- Steps to reproduce the issue
- Expected behavior vs. actual behavior
- Your environment details (OS, Python version, package version)
- Any error messages or tracebacks

## Suggesting Features

Use the [feature request template](https://github.com/mekala27-45/docmind-ai/issues/new?template=feature_request.md) to propose new functionality. Describe the use case and why the feature would be valuable.

---

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](https://github.com/mekala27-45/docmind-ai/blob/main/LICENSE).
