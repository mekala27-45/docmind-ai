"""Shared fixtures for DocMind AI test suite."""

from __future__ import annotations

from pathlib import Path

import pytest

from docmind_ai.core.models import (
    Chunk,
    DocumentMeta,
    ParsedDocument,
    TextBlock,
)


@pytest.fixture
def sample_text() -> str:
    """Return a multi-paragraph sample text about AI research."""
    return (
        "Artificial intelligence has transformed the way we process and "
        "understand large volumes of data. Machine learning algorithms can "
        "now identify patterns that would take humans years to discover. "
        "Deep learning, a subset of machine learning, uses neural networks "
        "with many layers to model complex relationships in data.\n\n"
        "Natural language processing enables computers to understand, "
        "interpret, and generate human language. Recent advances in "
        "transformer architectures have led to breakthroughs in text "
        "generation, translation, and summarization. Large language models "
        "such as GPT and BERT have set new benchmarks across many tasks.\n\n"
        "Retrieval-Augmented Generation combines information retrieval with "
        "language generation to produce more accurate and grounded answers. "
        "By retrieving relevant documents before generating a response, RAG "
        "systems reduce hallucinations and improve factual accuracy. This "
        "approach is widely used in enterprise question-answering systems."
    )


@pytest.fixture
def sample_markdown() -> str:
    """Return a markdown document about Python."""
    return (
        "# Introduction to Python\n\n"
        "Python is a versatile programming language used across many domains.\n\n"
        "## Features\n\n"
        "- **Dynamic typing** allows rapid prototyping.\n"
        "- *Extensive standard library* covers many use cases.\n"
        "- Simple syntax makes it easy to learn.\n\n"
        "## Data Science\n\n"
        "Python is the leading language for data science and machine learning. "
        "Libraries like NumPy, Pandas, and scikit-learn provide powerful tools "
        "for data analysis and modeling.\n\n"
        "## Web Development\n\n"
        "Frameworks such as Django and Flask make web development straightforward. "
        "Python's ecosystem includes tools for REST APIs, templating, and ORM."
    )


@pytest.fixture
def parsed_document(sample_text: str) -> ParsedDocument:
    """Return a ParsedDocument built from sample_text."""
    meta = DocumentMeta(
        filename="test_doc.txt",
        file_type="txt",
        page_count=1,
        char_count=len(sample_text),
        word_count=len(sample_text.split()),
    )
    blocks = [
        TextBlock(text=para.strip(), block_type="paragraph", page_number=1)
        for para in sample_text.split("\n\n")
        if para.strip()
    ]
    return ParsedDocument(meta=meta, blocks=blocks, full_text=sample_text)


@pytest.fixture
def sample_chunks(parsed_document: ParsedDocument) -> list[Chunk]:
    """Return a list of 5 Chunk objects derived from the parsed document."""
    text = parsed_document.full_text
    size = len(text) // 5
    chunks = []
    for i in range(5):
        start = i * size
        end = start + size if i < 4 else len(text)
        chunks.append(
            Chunk(
                text=text[start:end].strip(),
                doc_id=parsed_document.meta.id,
                doc_filename=parsed_document.meta.filename,
                chunk_index=i,
                page_number=1,
                strategy="fixed",
            )
        )
    return chunks


@pytest.fixture
def tmp_text_file(tmp_path: Path, sample_text: str) -> Path:
    """Write sample text to a temporary .txt file and return its path."""
    file = tmp_path / "sample.txt"
    file.write_text(sample_text, encoding="utf-8")
    return file


@pytest.fixture
def tmp_md_file(tmp_path: Path, sample_markdown: str) -> Path:
    """Write sample markdown to a temporary .md file and return its path."""
    file = tmp_path / "sample.md"
    file.write_text(sample_markdown, encoding="utf-8")
    return file
