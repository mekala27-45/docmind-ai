"""Plain text and Markdown parser."""

from __future__ import annotations

import logging
from pathlib import Path

from docmind_ai.core.exceptions import ParsingError
from docmind_ai.core.models import DocumentMeta, ParsedDocument, TextBlock
from docmind_ai.utils.text import clean_text, count_words

logger = logging.getLogger(__name__)


def parse_text(file_path: str | Path) -> ParsedDocument:
    """Parse a plain text file."""
    path = Path(file_path)
    if not path.exists():
        raise ParsingError(f"File not found: {path}")

    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
        text = clean_text(raw)

        blocks = _split_into_blocks(text)
        meta = DocumentMeta(
            filename=path.name,
            file_type="txt",
            page_count=1,
            char_count=len(text),
            word_count=count_words(text),
            file_size_bytes=path.stat().st_size,
        )

        return ParsedDocument(meta=meta, blocks=blocks, full_text=text)

    except Exception as e:
        raise ParsingError(f"Failed to parse text file: {e}") from e


def parse_markdown(file_path: str | Path) -> ParsedDocument:
    """Parse a Markdown file."""
    path = Path(file_path)
    if not path.exists():
        raise ParsingError(f"File not found: {path}")

    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
        text = clean_text(raw)

        blocks: list[TextBlock] = []
        current_section: str | None = None

        for line in text.split("\n"):
            stripped = line.strip()
            if stripped.startswith("#"):
                heading = stripped.lstrip("#").strip()
                current_section = heading
                blocks.append(TextBlock(
                    text=heading,
                    section=current_section,
                    block_type="heading",
                ))
            elif stripped:
                blocks.append(TextBlock(
                    text=stripped,
                    section=current_section,
                    block_type="paragraph",
                ))

        # Strip markdown syntax for clean text
        plain = _strip_markdown(text)

        meta = DocumentMeta(
            filename=path.name,
            file_type="md",
            page_count=1,
            char_count=len(plain),
            word_count=count_words(plain),
            file_size_bytes=path.stat().st_size,
        )

        return ParsedDocument(meta=meta, blocks=blocks, full_text=plain)

    except Exception as e:
        raise ParsingError(f"Failed to parse Markdown: {e}") from e


def parse_text_bytes(
    data: bytes, filename: str
) -> ParsedDocument:
    """Parse text/markdown from bytes."""
    import tempfile

    suffix = ".md" if filename.endswith(".md") else ".txt"
    with tempfile.NamedTemporaryFile(
        suffix=suffix, delete=False, mode="wb"
    ) as tmp:
        tmp.write(data)
        tmp.flush()
        if suffix == ".md":
            return parse_markdown(tmp.name)
        return parse_text(tmp.name)


def _split_into_blocks(text: str) -> list[TextBlock]:
    """Split text into paragraph blocks."""
    paragraphs = text.split("\n\n")
    blocks = []
    for para in paragraphs:
        para = para.strip()
        if para:
            blocks.append(TextBlock(text=para, block_type="paragraph"))
    return blocks


def _strip_markdown(text: str) -> str:
    """Remove common Markdown syntax."""
    import re

    text = re.sub(r"#{1,6}\s*", "", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = re.sub(r"`(.+?)`", r"\1", text)
    text = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", text)
    text = re.sub(r"^[-*+]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\d+\.\s+", "", text, flags=re.MULTILINE)
    return text.strip()
