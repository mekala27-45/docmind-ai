"""Tests for Pydantic domain models in docmind_ai.core.models."""

from __future__ import annotations

from datetime import datetime

from docmind_ai.core.models import (
    Answer,
    Chunk,
    Citation,
    CollectionStats,
    ConversationTurn,
    DocumentMeta,
    ParsedDocument,
    RetrievedChunk,
    SampleDoc,
    TextBlock,
)

# ---------------------------------------------------------------------------
# DocumentMeta
# ---------------------------------------------------------------------------

class TestDocumentMeta:
    """Tests for DocumentMeta model."""

    def test_default_id_generated(self):
        """Default id should be an 8-char UUID prefix."""
        meta = DocumentMeta(filename="test.txt", file_type="txt")
        assert len(meta.id) == 8

    def test_unique_ids(self):
        """Two instances should receive different default ids."""
        a = DocumentMeta(filename="a.txt", file_type="txt")
        b = DocumentMeta(filename="b.txt", file_type="txt")
        assert a.id != b.id

    def test_field_values(self):
        """Supplied fields should be stored correctly."""
        meta = DocumentMeta(
            filename="report.pdf",
            file_type="pdf",
            page_count=10,
            char_count=5000,
            word_count=800,
            file_size_bytes=12345,
        )
        assert meta.filename == "report.pdf"
        assert meta.file_type == "pdf"
        assert meta.page_count == 10
        assert meta.char_count == 5000
        assert meta.word_count == 800
        assert meta.file_size_bytes == 12345

    def test_uploaded_at_is_utc_datetime(self):
        """uploaded_at should be auto-set to a UTC datetime."""
        meta = DocumentMeta(filename="x.txt", file_type="txt")
        assert isinstance(meta.uploaded_at, datetime)
        assert meta.uploaded_at.tzinfo is not None

    def test_defaults_zero(self):
        """Numeric fields should default to zero."""
        meta = DocumentMeta(filename="x.txt", file_type="txt")
        assert meta.page_count == 0
        assert meta.char_count == 0
        assert meta.word_count == 0
        assert meta.file_size_bytes == 0


# ---------------------------------------------------------------------------
# TextBlock
# ---------------------------------------------------------------------------

class TestTextBlock:
    """Tests for TextBlock model."""

    def test_defaults(self):
        """Default block_type should be 'paragraph', page_number None."""
        block = TextBlock(text="Hello world")
        assert block.block_type == "paragraph"
        assert block.page_number is None
        assert block.section is None

    def test_page_number_optional(self):
        """page_number can be set or left as None."""
        with_page = TextBlock(text="abc", page_number=3)
        without_page = TextBlock(text="abc")
        assert with_page.page_number == 3
        assert without_page.page_number is None

    def test_custom_block_type(self):
        """block_type can be overridden."""
        block = TextBlock(text="Title", block_type="heading")
        assert block.block_type == "heading"


# ---------------------------------------------------------------------------
# ParsedDocument
# ---------------------------------------------------------------------------

class TestParsedDocument:
    """Tests for ParsedDocument.is_empty property."""

    def test_is_empty_true_when_no_text(self):
        """is_empty should be True when full_text is blank."""
        meta = DocumentMeta(filename="empty.txt", file_type="txt")
        doc = ParsedDocument(meta=meta, full_text="")
        assert doc.is_empty is True

    def test_is_empty_true_when_whitespace_only(self):
        """is_empty should be True for whitespace-only full_text."""
        meta = DocumentMeta(filename="ws.txt", file_type="txt")
        doc = ParsedDocument(meta=meta, full_text="   \n\n  ")
        assert doc.is_empty is True

    def test_is_empty_false_with_content(self, parsed_document):
        """is_empty should be False when full_text has content."""
        assert parsed_document.is_empty is False


# ---------------------------------------------------------------------------
# Chunk
# ---------------------------------------------------------------------------

class TestChunk:
    """Tests for Chunk model."""

    def test_model_post_init_sets_char_count(self):
        """char_count should be auto-computed from text length."""
        c = Chunk(text="Hello world!", doc_id="d1")
        assert c.char_count == len("Hello world!")

    def test_explicit_char_count_not_overridden(self):
        """Explicitly set non-zero char_count should be kept."""
        c = Chunk(text="abc", doc_id="d1", char_count=999)
        assert c.char_count == 999

    def test_id_generation(self):
        """Chunk id should be auto-generated as 8-char string."""
        c = Chunk(text="data", doc_id="d1")
        assert len(c.id) == 8

    def test_defaults(self):
        """Default fields should have sensible values."""
        c = Chunk(text="data", doc_id="d1")
        assert c.doc_filename == ""
        assert c.page_number is None
        assert c.section is None
        assert c.chunk_index == 0
        assert c.strategy == "fixed"


# ---------------------------------------------------------------------------
# RetrievedChunk
# ---------------------------------------------------------------------------

class TestRetrievedChunk:
    """Tests for RetrievedChunk model."""

    def test_defaults(self):
        """score and rank should default to 0."""
        chunk = Chunk(text="t", doc_id="d")
        rc = RetrievedChunk(chunk=chunk)
        assert rc.score == 0.0
        assert rc.rank == 0

    def test_custom_values(self):
        """score and rank can be set."""
        chunk = Chunk(text="t", doc_id="d")
        rc = RetrievedChunk(chunk=chunk, score=0.95, rank=1)
        assert rc.score == 0.95
        assert rc.rank == 1


# ---------------------------------------------------------------------------
# Citation
# ---------------------------------------------------------------------------

class TestCitation:
    """Tests for Citation model."""

    def test_fields(self):
        """All citation fields should be stored correctly."""
        c = Citation(
            doc_filename="report.pdf",
            page_number=5,
            section="Introduction",
            text_snippet="AI is transforming...",
            relevance_score=0.88,
        )
        assert c.doc_filename == "report.pdf"
        assert c.page_number == 5
        assert c.section == "Introduction"
        assert c.text_snippet == "AI is transforming..."
        assert c.relevance_score == 0.88

    def test_optional_defaults(self):
        """Optional fields should default correctly."""
        c = Citation(doc_filename="x.txt")
        assert c.page_number is None
        assert c.section is None
        assert c.text_snippet == ""
        assert c.relevance_score == 0.0


# ---------------------------------------------------------------------------
# Answer
# ---------------------------------------------------------------------------

class TestAnswer:
    """Tests for Answer model."""

    def test_total_time_ms(self):
        """total_time_ms should sum retrieval and generation times."""
        a = Answer(
            question="Q?",
            answer_text="A.",
            retrieval_time_ms=50.0,
            generation_time_ms=150.0,
        )
        assert a.total_time_ms == 200.0

    def test_timestamp_auto_set(self):
        """timestamp should be auto-populated."""
        a = Answer(question="Q?", answer_text="A.")
        assert isinstance(a.timestamp, datetime)
        assert a.timestamp.tzinfo is not None

    def test_defaults(self):
        """Default values for optional fields."""
        a = Answer(question="Q?", answer_text="A.")
        assert a.confidence == 0.0
        assert a.model_used == ""
        assert a.chunks_retrieved == 0
        assert a.citations == []

    def test_id_generated(self):
        """id should be auto-generated."""
        a = Answer(question="Q?", answer_text="A.")
        assert len(a.id) == 8


# ---------------------------------------------------------------------------
# ConversationTurn
# ---------------------------------------------------------------------------

class TestConversationTurn:
    """Tests for ConversationTurn model."""

    def test_role_and_content(self):
        """role and content should be stored."""
        turn = ConversationTurn(role="user", content="Hello")
        assert turn.role == "user"
        assert turn.content == "Hello"

    def test_answer_optional(self):
        """answer should default to None."""
        turn = ConversationTurn(role="assistant", content="Hi")
        assert turn.answer is None

    def test_timestamp_auto_set(self):
        """timestamp should be auto-set."""
        turn = ConversationTurn(role="user", content="Hi")
        assert isinstance(turn.timestamp, datetime)


# ---------------------------------------------------------------------------
# CollectionStats
# ---------------------------------------------------------------------------

class TestCollectionStats:
    """Tests for CollectionStats model."""

    def test_defaults(self):
        """All numeric fields should default to zero; collections to empty."""
        s = CollectionStats()
        assert s.total_documents == 0
        assert s.total_chunks == 0
        assert s.total_pages == 0
        assert s.total_words == 0
        assert s.avg_chunk_size == 0.0
        assert s.file_types == {}
        assert s.documents == []


# ---------------------------------------------------------------------------
# SampleDoc
# ---------------------------------------------------------------------------

class TestSampleDoc:
    """Tests for SampleDoc model."""

    def test_all_fields(self):
        """All SampleDoc fields should be stored."""
        sd = SampleDoc(
            name="ai_paper",
            display_name="AI Research Paper",
            description="A sample paper about AI.",
            filename="ai_paper.pdf",
            icon="U+1F4D1",
        )
        assert sd.name == "ai_paper"
        assert sd.display_name == "AI Research Paper"
        assert sd.description == "A sample paper about AI."
        assert sd.filename == "ai_paper.pdf"
        assert sd.icon == "U+1F4D1"

    def test_default_icon(self):
        """Default icon should be set when not specified."""
        sd = SampleDoc(
            name="x",
            display_name="X",
            description="Desc",
            filename="x.txt",
        )
        assert sd.icon is not None
        assert len(sd.icon) > 0
