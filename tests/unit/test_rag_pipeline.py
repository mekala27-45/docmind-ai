"""Tests for RAGPipeline in docmind_ai.ai.rag_pipeline.

IMPORTANT: All tests mock the VectorStore — no real ChromaDB is used.
"""

from __future__ import annotations

from unittest.mock import MagicMock

from docmind_ai.ai.base import BaseProvider
from docmind_ai.ai.mock_provider import MockProvider
from docmind_ai.ai.rag_pipeline import RAGPipeline
from docmind_ai.core.models import Answer, Chunk, RetrievedChunk

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_retrieved_chunks(
    n: int = 3,
    doc_filename: str = "doc.txt",
    base_score: float = 0.8,
) -> list[RetrievedChunk]:
    """Create a list of RetrievedChunk objects for testing."""
    chunks = []
    for i in range(n):
        chunk = Chunk(
            text=f"Chunk {i} about artificial intelligence and machine learning.",
            doc_id=f"d{i}",
            doc_filename=doc_filename,
            page_number=i + 1,
            chunk_index=i,
        )
        chunks.append(RetrievedChunk(
            chunk=chunk,
            score=round(base_score - i * 0.1, 2),
            rank=i + 1,
        ))
    return chunks


def _make_mock_store(retrieved: list[RetrievedChunk] | None = None):
    """Create a mocked VectorStore with a search method."""
    store = MagicMock()
    store.search.return_value = retrieved if retrieved is not None else []
    return store


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestAsk:
    """Tests for RAGPipeline.ask."""

    def test_returns_answer_when_store_returns_results(self):
        """ask should return an Answer with text from chunks."""
        retrieved = _make_retrieved_chunks(3)
        store = _make_mock_store(retrieved)
        provider = MockProvider()

        pipeline = RAGPipeline(vector_store=store, provider=provider)
        answer = pipeline.ask("What is AI?")

        assert isinstance(answer, Answer)
        assert answer.question == "What is AI?"
        assert len(answer.answer_text) > 0
        assert answer.chunks_retrieved == 3
        assert answer.confidence > 0.0
        assert answer.model_used == "Mock Provider (Extractive)"

    def test_returns_low_confidence_when_no_results(self):
        """ask should return a low-confidence answer when store returns nothing."""
        store = _make_mock_store([])
        provider = MockProvider()

        pipeline = RAGPipeline(vector_store=store, provider=provider)
        answer = pipeline.ask("What is quantum computing?")

        assert isinstance(answer, Answer)
        assert answer.confidence == 0.0
        assert "couldn't find" in answer.answer_text.lower()
        assert answer.chunks_retrieved == 0

    def test_updates_conversation_history(self):
        """ask should add entries to the conversation history."""
        retrieved = _make_retrieved_chunks(2)
        store = _make_mock_store(retrieved)
        pipeline = RAGPipeline(vector_store=store, provider=MockProvider())

        pipeline.ask("First question?")
        assert len(pipeline._conversation) == 2  # user + assistant

        pipeline.ask("Second question?")
        assert len(pipeline._conversation) == 4

    def test_calls_store_search_with_correct_params(self):
        """ask should pass question and top_k to store.search."""
        store = _make_mock_store([])
        pipeline = RAGPipeline(
            vector_store=store, provider=MockProvider(), top_k=7, min_relevance=0.5
        )

        pipeline.ask("test query", doc_filter="report.pdf")

        store.search.assert_called_once_with(
            query="test query",
            top_k=7,
            min_score=0.5,
            doc_filter="report.pdf",
        )

    def test_timing_fields_populated(self):
        """Answer should have retrieval_time_ms and generation_time_ms set."""
        retrieved = _make_retrieved_chunks(1)
        store = _make_mock_store(retrieved)
        pipeline = RAGPipeline(vector_store=store, provider=MockProvider())

        answer = pipeline.ask("Test?")
        assert answer.retrieval_time_ms >= 0
        assert answer.generation_time_ms >= 0


class TestBuildCitations:
    """Tests for RAGPipeline._build_citations."""

    def test_deduplicates_by_doc_and_page(self):
        """Citations should be deduplicated by doc_filename + page_number."""
        # Two chunks from same doc + page, one from different page
        chunks = [
            RetrievedChunk(
                chunk=Chunk(
                    text="chunk A",
                    doc_id="d1",
                    doc_filename="report.pdf",
                    page_number=1,
                ),
                score=0.9,
                rank=1,
            ),
            RetrievedChunk(
                chunk=Chunk(
                    text="chunk B",
                    doc_id="d1",
                    doc_filename="report.pdf",
                    page_number=1,
                ),
                score=0.8,
                rank=2,
            ),
            RetrievedChunk(
                chunk=Chunk(
                    text="chunk C",
                    doc_id="d1",
                    doc_filename="report.pdf",
                    page_number=2,
                ),
                score=0.7,
                rank=3,
            ),
        ]

        citations = RAGPipeline._build_citations(chunks)
        assert len(citations) == 2  # page 1 and page 2 (deduplicated)

    def test_max_five_citations(self):
        """Should return at most 5 citations."""
        chunks = []
        for i in range(10):
            chunks.append(RetrievedChunk(
                chunk=Chunk(
                    text=f"chunk {i}",
                    doc_id=f"d{i}",
                    doc_filename=f"doc{i}.pdf",
                    page_number=i,
                ),
                score=0.9 - i * 0.05,
                rank=i + 1,
            ))
        citations = RAGPipeline._build_citations(chunks)
        assert len(citations) <= 5

    def test_citation_fields_populated(self):
        """Citations should carry filename, page, and score."""
        chunks = _make_retrieved_chunks(1, doc_filename="data.txt", base_score=0.95)
        citations = RAGPipeline._build_citations(chunks)
        assert len(citations) == 1
        c = citations[0]
        assert c.doc_filename == "data.txt"
        assert c.page_number == 1
        assert c.relevance_score == 0.95


class TestCalculateConfidence:
    """Tests for RAGPipeline._calculate_confidence."""

    def test_weighted_formula(self):
        """Confidence = 0.6 * top_score + 0.4 * avg_score."""
        chunks = [
            RetrievedChunk(
                chunk=Chunk(text="a", doc_id="d"),
                score=0.9,
                rank=1,
            ),
            RetrievedChunk(
                chunk=Chunk(text="b", doc_id="d"),
                score=0.5,
                rank=2,
            ),
        ]
        confidence = RAGPipeline._calculate_confidence(chunks)
        # top=0.9, avg=0.7, expected = 0.6*0.9 + 0.4*0.7 = 0.54 + 0.28 = 0.82
        expected = round(0.6 * 0.9 + 0.4 * 0.7, 3)
        assert confidence == expected

    def test_zero_for_empty(self):
        """Empty list should return 0.0."""
        assert RAGPipeline._calculate_confidence([]) == 0.0

    def test_single_chunk(self):
        """Single chunk should use its score for both top and avg."""
        chunks = [
            RetrievedChunk(
                chunk=Chunk(text="a", doc_id="d"),
                score=0.75,
                rank=1,
            ),
        ]
        confidence = RAGPipeline._calculate_confidence(chunks)
        # 0.6 * 0.75 + 0.4 * 0.75 = 0.75
        assert confidence == 0.75


class TestClearConversation:
    """Tests for RAGPipeline.clear_conversation."""

    def test_resets_history(self):
        """clear_conversation should empty the conversation list."""
        store = _make_mock_store(_make_retrieved_chunks(1))
        pipeline = RAGPipeline(vector_store=store, provider=MockProvider())

        pipeline.ask("Question 1?")
        assert len(pipeline._conversation) > 0

        pipeline.clear_conversation()
        assert len(pipeline._conversation) == 0


class TestProviderFallback:
    """Tests for provider error fallback behavior."""

    def test_falls_back_to_mock_on_error(self):
        """If provider.generate_answer raises, should fall back to MockProvider."""
        retrieved = _make_retrieved_chunks(2)
        store = _make_mock_store(retrieved)

        # Create a provider that raises on generate_answer
        failing_provider = MagicMock(spec=BaseProvider)
        failing_provider.name = "Failing Provider"
        failing_provider.generate_answer.side_effect = RuntimeError("API error")

        pipeline = RAGPipeline(vector_store=store, provider=failing_provider)
        answer = pipeline.ask("What is AI?")

        # Should still return an answer (from MockProvider fallback)
        assert isinstance(answer, Answer)
        assert len(answer.answer_text) > 0
        # The model_used should reflect the original provider name
        assert answer.model_used == "Failing Provider"
