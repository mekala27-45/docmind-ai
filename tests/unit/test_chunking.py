"""Tests for all chunking strategies and the chunking router."""

from __future__ import annotations

import pytest

from docmind_ai.chunking.fixed import FixedChunker
from docmind_ai.chunking.recursive import RecursiveChunker
from docmind_ai.chunking.router import chunk_document, get_chunker, list_strategies
from docmind_ai.chunking.semantic import SemanticChunker
from docmind_ai.chunking.sentence import SentenceChunker
from docmind_ai.core.exceptions import ChunkingError
from docmind_ai.core.models import DocumentMeta, ParsedDocument, TextBlock


def _make_empty_doc() -> ParsedDocument:
    """Helper to create a ParsedDocument with empty text."""
    meta = DocumentMeta(filename="empty.txt", file_type="txt")
    return ParsedDocument(meta=meta, blocks=[], full_text="")


def _make_short_doc() -> ParsedDocument:
    """Helper to create a very short document (single sentence)."""
    text = "This is a single sentence about artificial intelligence."
    meta = DocumentMeta(filename="short.txt", file_type="txt", char_count=len(text))
    blocks = [TextBlock(text=text, block_type="paragraph")]
    return ParsedDocument(meta=meta, blocks=blocks, full_text=text)


# ---------------------------------------------------------------------------
# FixedChunker
# ---------------------------------------------------------------------------

class TestFixedChunker:
    """Tests for FixedChunker."""

    def test_produces_chunks(self, parsed_document: ParsedDocument):
        """Should produce one or more chunks from a document."""
        chunker = FixedChunker(chunk_size=200, chunk_overlap=20)
        chunks = chunker.chunk(parsed_document)
        assert len(chunks) >= 1

    def test_respects_chunk_size(self, parsed_document: ParsedDocument):
        """Each chunk text should not exceed chunk_size (or only slightly due to stripping)."""
        size = 200
        chunker = FixedChunker(chunk_size=size, chunk_overlap=20)
        chunks = chunker.chunk(parsed_document)
        for c in chunks:
            assert len(c.text) <= size + 10  # small tolerance for stripping

    def test_handles_empty_text(self):
        """Empty document should produce no chunks."""
        chunker = FixedChunker()
        chunks = chunker.chunk(_make_empty_doc())
        assert chunks == []

    def test_chunk_metadata(self, parsed_document: ParsedDocument):
        """Chunks should carry doc_id and doc_filename from the document."""
        chunker = FixedChunker(chunk_size=200, chunk_overlap=20)
        chunks = chunker.chunk(parsed_document)
        for c in chunks:
            assert c.doc_id == parsed_document.meta.id
            assert c.doc_filename == parsed_document.meta.filename
            assert c.strategy == "fixed"


# ---------------------------------------------------------------------------
# SentenceChunker
# ---------------------------------------------------------------------------

class TestSentenceChunker:
    """Tests for SentenceChunker."""

    def test_groups_sentences(self, parsed_document: ParsedDocument):
        """Should produce chunks by grouping sentences."""
        chunker = SentenceChunker(chunk_size=200, chunk_overlap=20)
        chunks = chunker.chunk(parsed_document)
        assert len(chunks) >= 1

    def test_handles_single_sentence(self):
        """A document with one sentence should produce one chunk."""
        doc = _make_short_doc()
        chunker = SentenceChunker(chunk_size=500, chunk_overlap=20)
        chunks = chunker.chunk(doc)
        assert len(chunks) >= 1

    def test_handles_empty(self):
        """Empty document should return no chunks."""
        chunker = SentenceChunker()
        assert chunker.chunk(_make_empty_doc()) == []

    def test_strategy_name(self):
        """Strategy name should be 'sentence'."""
        assert SentenceChunker.strategy_name == "sentence"


# ---------------------------------------------------------------------------
# RecursiveChunker
# ---------------------------------------------------------------------------

class TestRecursiveChunker:
    """Tests for RecursiveChunker."""

    def test_splits_paragraphs(self, parsed_document: ParsedDocument):
        """Should split text using paragraph and sentence separators."""
        chunker = RecursiveChunker(chunk_size=200, chunk_overlap=20)
        chunks = chunker.chunk(parsed_document)
        assert len(chunks) >= 1

    def test_handles_empty(self):
        """Empty document should return no chunks."""
        chunker = RecursiveChunker()
        assert chunker.chunk(_make_empty_doc()) == []

    def test_strategy_name(self):
        """Strategy name should be 'recursive'."""
        assert RecursiveChunker.strategy_name == "recursive"

    def test_chunk_indices_sequential(self, parsed_document: ParsedDocument):
        """Chunk indices should be sequential starting from 0."""
        chunker = RecursiveChunker(chunk_size=200, chunk_overlap=20)
        chunks = chunker.chunk(parsed_document)
        for i, c in enumerate(chunks):
            assert c.chunk_index == i


# ---------------------------------------------------------------------------
# SemanticChunker
# ---------------------------------------------------------------------------

class TestSemanticChunker:
    """Tests for SemanticChunker."""

    def test_groups_by_topic(self, parsed_document: ParsedDocument):
        """Should produce chunks grouped by topic similarity."""
        chunker = SemanticChunker(chunk_size=300, chunk_overlap=20)
        chunks = chunker.chunk(parsed_document)
        assert len(chunks) >= 1

    def test_handles_empty(self):
        """Empty document should return no chunks."""
        chunker = SemanticChunker()
        assert chunker.chunk(_make_empty_doc()) == []

    def test_strategy_name(self):
        """Strategy name should be 'semantic'."""
        assert SemanticChunker.strategy_name == "semantic"

    def test_word_overlap_identical(self):
        """Identical texts should have high overlap."""
        text = "machine learning algorithms"
        score = SemanticChunker._word_overlap(text, text)
        assert score > 0

    def test_word_overlap_disjoint(self):
        """Completely different texts should have zero overlap."""
        score = SemanticChunker._word_overlap("apple banana", "car train")
        assert score == 0.0

    def test_similarity_threshold(self, parsed_document: ParsedDocument):
        """Lower similarity_threshold should produce fewer (larger) chunks."""
        few = SemanticChunker(chunk_size=1000, similarity_threshold=0.01)
        many = SemanticChunker(chunk_size=200, similarity_threshold=0.9)
        chunks_few = few.chunk(parsed_document)
        chunks_many = many.chunk(parsed_document)
        # With a large chunk_size and low threshold we should get fewer chunks
        assert len(chunks_few) <= len(chunks_many) + 1  # tolerance


# ---------------------------------------------------------------------------
# chunk_document router
# ---------------------------------------------------------------------------

class TestChunkDocumentRouter:
    """Tests for chunk_document router function."""

    @pytest.mark.parametrize("strategy", ["fixed", "sentence", "recursive", "semantic"])
    def test_works_with_all_strategies(self, parsed_document: ParsedDocument, strategy: str):
        """chunk_document should work with all four strategy names."""
        chunks = chunk_document(parsed_document, strategy=strategy, chunk_size=200)
        assert isinstance(chunks, list)
        # chunks may be empty if all are below min_size filter (30 chars)
        # but with our sample text they should not be
        assert len(chunks) >= 1


# ---------------------------------------------------------------------------
# list_strategies
# ---------------------------------------------------------------------------

class TestListStrategies:
    """Tests for list_strategies."""

    def test_returns_four(self):
        """Should return exactly 4 strategy names."""
        strategies = list_strategies()
        assert len(strategies) == 4
        assert set(strategies) == {"fixed", "sentence", "recursive", "semantic"}


# ---------------------------------------------------------------------------
# get_chunker with invalid strategy
# ---------------------------------------------------------------------------

class TestGetChunkerInvalid:
    """Tests for get_chunker with invalid input."""

    def test_raises_chunking_error(self):
        """Unknown strategy should raise ChunkingError."""
        with pytest.raises(ChunkingError):
            get_chunker(strategy="nonexistent")
