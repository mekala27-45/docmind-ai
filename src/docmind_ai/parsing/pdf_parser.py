"""PDF document parser using pdfplumber."""

from __future__ import annotations

import logging
from pathlib import Path

from docmind_ai.core.exceptions import ParsingError
from docmind_ai.core.models import DocumentMeta, ParsedDocument, TextBlock
from docmind_ai.utils.text import clean_text, count_words

logger = logging.getLogger(__name__)


def parse_pdf(file_path: str | Path) -> ParsedDocument:
    """Parse a PDF file into a ParsedDocument."""
    try:
        import pdfplumber
    except ImportError as e:
        raise ParsingError("pdfplumber is required for PDF parsing") from e

    path = Path(file_path)
    if not path.exists():
        raise ParsingError(f"File not found: {path}")

    try:
        blocks: list[TextBlock] = []
        full_parts: list[str] = []

        with pdfplumber.open(path) as pdf:
            page_count = len(pdf.pages)

            for i, page in enumerate(pdf.pages, 1):
                text = page.extract_text() or ""
                text = clean_text(text)

                if text:
                    blocks.append(TextBlock(
                        text=text,
                        page_number=i,
                        block_type="paragraph",
                    ))
                    full_parts.append(text)

                # Extract tables as separate blocks
                tables = page.extract_tables()
                for table in tables:
                    if table:
                        table_text = _format_table(table)
                        if table_text:
                            blocks.append(TextBlock(
                                text=table_text,
                                page_number=i,
                                block_type="table",
                            ))
                            full_parts.append(table_text)

        full_text = "\n\n".join(full_parts)
        meta = DocumentMeta(
            filename=path.name,
            file_type="pdf",
            page_count=page_count,
            char_count=len(full_text),
            word_count=count_words(full_text),
            file_size_bytes=path.stat().st_size,
        )

        return ParsedDocument(meta=meta, blocks=blocks, full_text=full_text)

    except Exception as e:
        raise ParsingError(f"Failed to parse PDF: {e}") from e


def parse_pdf_bytes(data: bytes, filename: str) -> ParsedDocument:
    """Parse PDF from bytes (e.g., Streamlit upload)."""
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(data)
        tmp.flush()
        return parse_pdf(tmp.name)


def _format_table(table: list) -> str:
    """Format a table as readable text."""
    rows = []
    for row in table:
        cells = [str(c).strip() if c else "" for c in row]
        rows.append(" | ".join(cells))
    return "\n".join(rows)
