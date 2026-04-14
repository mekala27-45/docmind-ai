"""Tests for text/markdown parsing and the parse router."""

from __future__ import annotations

from pathlib import Path

import pytest

from docmind_ai.core.exceptions import UnsupportedFormatError
from docmind_ai.parsing.router import parse_bytes, parse_file
from docmind_ai.parsing.text_parser import parse_markdown, parse_text, parse_text_bytes


class TestParseText:
    """Tests for parse_text."""

    def test_returns_parsed_document(self, tmp_text_file: Path):
        """parse_text should return a ParsedDocument with correct meta."""
        doc = parse_text(tmp_text_file)
        assert doc.meta.filename == "sample.txt"
        assert doc.meta.file_type == "txt"
        assert doc.meta.page_count == 1
        assert doc.meta.char_count > 0
        assert doc.meta.word_count > 0

    def test_full_text_populated(self, tmp_text_file: Path):
        """full_text should contain the file content."""
        doc = parse_text(tmp_text_file)
        assert "Artificial intelligence" in doc.full_text

    def test_blocks_created(self, tmp_text_file: Path):
        """Paragraph blocks should be created from the text."""
        doc = parse_text(tmp_text_file)
        assert len(doc.blocks) >= 1
        assert all(b.block_type == "paragraph" for b in doc.blocks)

    def test_file_not_found_raises(self, tmp_path: Path):
        """Missing file should raise ParsingError."""
        from docmind_ai.core.exceptions import ParsingError
        with pytest.raises(ParsingError):
            parse_text(tmp_path / "nonexistent.txt")


class TestParseMarkdown:
    """Tests for parse_markdown."""

    def test_strips_markdown_syntax(self, tmp_md_file: Path):
        """full_text should not contain markdown heading markers."""
        doc = parse_markdown(tmp_md_file)
        # Heading markers (#) should be stripped from full_text
        assert not any(line.startswith("#") for line in doc.full_text.split("\n") if line.strip())

    def test_extracts_sections(self, tmp_md_file: Path):
        """Heading blocks should be extracted with section names."""
        doc = parse_markdown(tmp_md_file)
        headings = [b for b in doc.blocks if b.block_type == "heading"]
        assert len(headings) >= 1
        heading_texts = [h.text for h in headings]
        assert "Introduction to Python" in heading_texts or any(
            "Python" in t for t in heading_texts
        )

    def test_meta_file_type(self, tmp_md_file: Path):
        """Meta file_type should be 'md'."""
        doc = parse_markdown(tmp_md_file)
        assert doc.meta.file_type == "md"

    def test_meta_filename(self, tmp_md_file: Path):
        """Meta filename should match the file."""
        doc = parse_markdown(tmp_md_file)
        assert doc.meta.filename == "sample.md"


class TestParseTextBytes:
    """Tests for parse_text_bytes."""

    def test_works_with_bytes_input(self, sample_text: str):
        """Should accept bytes and return a ParsedDocument."""
        data = sample_text.encode("utf-8")
        doc = parse_text_bytes(data, filename="test.txt")
        # parse_text_bytes uses a temp file, so filename in meta is the temp name
        assert doc.meta.file_type == "txt"
        assert doc.meta.char_count > 0
        assert "Artificial intelligence" in doc.full_text

    def test_works_with_md_bytes(self, sample_markdown: str):
        """Should correctly route .md bytes to markdown parser."""
        data = sample_markdown.encode("utf-8")
        doc = parse_text_bytes(data, filename="test.md")
        assert doc.meta.file_type == "md"


class TestParseFileRouter:
    """Tests for the parse_file router."""

    def test_routes_txt_correctly(self, tmp_text_file: Path):
        """parse_file should handle .txt files."""
        doc = parse_file(tmp_text_file)
        assert doc.meta.file_type == "txt"
        assert doc.meta.char_count > 0

    def test_routes_md_correctly(self, tmp_md_file: Path):
        """parse_file should handle .md files."""
        doc = parse_file(tmp_md_file)
        assert doc.meta.file_type == "md"

    def test_raises_for_unsupported_format(self, tmp_path: Path):
        """parse_file should raise UnsupportedFormatError for .xyz."""
        bad_file = tmp_path / "file.xyz"
        bad_file.write_text("content", encoding="utf-8")
        with pytest.raises(UnsupportedFormatError):
            parse_file(bad_file)


class TestParseBytesRouter:
    """Tests for the parse_bytes router."""

    def test_raises_for_unknown_type(self):
        """parse_bytes should raise UnsupportedFormatError for unknown extensions."""
        with pytest.raises(UnsupportedFormatError):
            parse_bytes(b"data", filename="unknown.xyz")
