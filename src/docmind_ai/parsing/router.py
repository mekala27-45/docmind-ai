"""Route file parsing to the correct parser."""

from __future__ import annotations

from pathlib import Path

from docmind_ai.core.constants import SUPPORTED_FILE_TYPES
from docmind_ai.core.exceptions import UnsupportedFormatError
from docmind_ai.core.models import ParsedDocument
from docmind_ai.parsing.docx_parser import parse_docx, parse_docx_bytes
from docmind_ai.parsing.pdf_parser import parse_pdf, parse_pdf_bytes
from docmind_ai.parsing.text_parser import (
    parse_markdown,
    parse_text,
    parse_text_bytes,
)


def parse_file(file_path: str | Path) -> ParsedDocument:
    """Parse a file by detecting its type."""
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext not in SUPPORTED_FILE_TYPES:
        raise UnsupportedFormatError(
            f"Unsupported format: {ext}. "
            f"Supported: {list(SUPPORTED_FILE_TYPES.keys())}"
        )

    if ext == ".pdf":
        return parse_pdf(path)
    elif ext == ".docx":
        return parse_docx(path)
    elif ext == ".md":
        return parse_markdown(path)
    else:
        return parse_text(path)


def parse_bytes(
    data: bytes, filename: str
) -> ParsedDocument:
    """Parse file from bytes (Streamlit upload)."""
    ext = Path(filename).suffix.lower()

    if ext not in SUPPORTED_FILE_TYPES:
        raise UnsupportedFormatError(
            f"Unsupported format: {ext}. "
            f"Supported: {list(SUPPORTED_FILE_TYPES.keys())}"
        )

    if ext == ".pdf":
        return parse_pdf_bytes(data, filename)
    elif ext == ".docx":
        return parse_docx_bytes(data, filename)
    else:
        return parse_text_bytes(data, filename)


def get_supported_types() -> list[str]:
    """Get list of supported file extensions."""
    return list(SUPPORTED_FILE_TYPES.keys())
