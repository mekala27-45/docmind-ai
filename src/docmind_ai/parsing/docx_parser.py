"""Word document parser using python-docx."""

from __future__ import annotations

import logging
from pathlib import Path

from docmind_ai.core.exceptions import ParsingError
from docmind_ai.core.models import DocumentMeta, ParsedDocument, TextBlock
from docmind_ai.utils.text import clean_text, count_words

logger = logging.getLogger(__name__)


def parse_docx(file_path: str | Path) -> ParsedDocument:
    """Parse a DOCX file into a ParsedDocument."""
    try:
        from docx import Document
    except ImportError as e:
        raise ParsingError("python-docx is required for DOCX parsing") from e

    path = Path(file_path)
    if not path.exists():
        raise ParsingError(f"File not found: {path}")

    try:
        doc = Document(str(path))
        blocks: list[TextBlock] = []
        full_parts: list[str] = []
        current_section: str | None = None

        for para in doc.paragraphs:
            text = clean_text(para.text)
            if not text:
                continue

            # Detect headings
            if para.style and para.style.name.startswith("Heading"):
                current_section = text
                blocks.append(TextBlock(
                    text=text,
                    section=current_section,
                    block_type="heading",
                ))
            else:
                blocks.append(TextBlock(
                    text=text,
                    section=current_section,
                    block_type="paragraph",
                ))

            full_parts.append(text)

        # Extract tables
        for table in doc.tables:
            rows = []
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells]
                rows.append(" | ".join(cells))
            table_text = "\n".join(rows)
            if table_text.strip():
                blocks.append(TextBlock(
                    text=clean_text(table_text),
                    section=current_section,
                    block_type="table",
                ))
                full_parts.append(table_text)

        full_text = "\n\n".join(full_parts)
        meta = DocumentMeta(
            filename=path.name,
            file_type="docx",
            page_count=0,
            char_count=len(full_text),
            word_count=count_words(full_text),
            file_size_bytes=path.stat().st_size,
        )

        return ParsedDocument(meta=meta, blocks=blocks, full_text=full_text)

    except Exception as e:
        raise ParsingError(f"Failed to parse DOCX: {e}") from e


def parse_docx_bytes(data: bytes, filename: str) -> ParsedDocument:
    """Parse DOCX from bytes."""
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
        tmp.write(data)
        tmp.flush()
        return parse_docx(tmp.name)
