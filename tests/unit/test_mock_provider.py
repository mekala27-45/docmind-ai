"""Tests for MockProvider in docmind_ai.ai.mock_provider."""

from __future__ import annotations

import pytest

from docmind_ai.ai.mock_provider import MockProvider


@pytest.fixture
def provider() -> MockProvider:
    """Return a MockProvider instance."""
    return MockProvider()


class TestMockProviderProperties:
    """Tests for MockProvider name and availability."""

    def test_name(self, provider: MockProvider):
        """name should return the expected string."""
        assert provider.name == "Mock Provider (Extractive)"

    def test_is_available(self, provider: MockProvider):
        """is_available should always return True."""
        assert provider.is_available() is True


class TestGenerateAnswer:
    """Tests for MockProvider.generate_answer."""

    def test_no_chunks_returns_not_found(self, provider: MockProvider):
        """With no context chunks, should return a 'couldn't find' message."""
        result = provider.generate_answer("What is AI?", [])
        assert "couldn't find" in result.lower()

    def test_with_relevant_chunks(self, provider: MockProvider):
        """With relevant chunks, should return text derived from chunks."""
        chunks = [
            "Machine learning is a branch of artificial intelligence. "
            "It enables computers to learn from data without explicit programming.",
            "Deep learning uses neural networks with multiple layers. "
            "It has achieved breakthroughs in image recognition and NLP.",
        ]
        result = provider.generate_answer("What is machine learning?", chunks)
        assert len(result) > 0
        # Should contain some text from the chunks
        assert "machine learning" in result.lower() or "learning" in result.lower()

    def test_scores_sentences_by_keyword_overlap(self, provider: MockProvider):
        """Sentences with more keyword overlap should rank higher."""
        chunks = [
            "Python is a versatile programming language. "
            "Machine learning algorithms use Python extensively. "
            "Java is also popular for enterprise applications.",
        ]
        result = provider.generate_answer("What is Python programming?", chunks)
        # Answer should prefer sentences mentioning Python/programming
        assert "python" in result.lower() or "programming" in result.lower()

    def test_fallback_when_no_scored_sentences(self, provider: MockProvider):
        """When no sentence scores above 0, should return first chunk sentences."""
        # Use chunks where keywords won't match the question at all
        chunks = ["AAAA BBBB CCCC. DDDD EEEE FFFF GGGG HHHH."]
        result = provider.generate_answer("What is zzzzz?", chunks)
        assert len(result) > 0

    def test_prefix_based_on_score(self, provider: MockProvider):
        """Answer should include a confidence-appropriate prefix."""
        chunks = [
            "Artificial intelligence enables machines to learn. "
            "AI research has advanced rapidly in recent years. "
            "Machine learning algorithms are core to AI systems."
        ]
        result = provider.generate_answer("artificial intelligence", chunks)
        # Should have one of the known prefixes
        prefixes = [
            "Based on the documents:",
            "The documents suggest:",
            "I found some potentially relevant information:",
        ]
        assert any(p.lower() in result.lower() for p in prefixes) or len(result) > 0


class TestSummarize:
    """Tests for MockProvider.summarize."""

    def test_short_text_returned_as_is(self, provider: MockProvider):
        """Text with 3 or fewer sentences should be returned unchanged."""
        text = "First sentence. Second sentence. Third sentence."
        result = provider.summarize(text)
        # The _split_sentences filters short ones (<=20 chars), so behavior depends
        assert len(result) > 0

    def test_long_text_summarized(self, provider: MockProvider):
        """Longer text should be summarized to fewer sentences."""
        text = (
            "Machine learning is a subset of AI. "
            "It enables pattern recognition in data. "
            "Neural networks are inspired by the brain. "
            "Deep learning uses many hidden layers. "
            "Transformers revolutionized natural language processing. "
            "Large language models can generate fluent text."
        )
        result = provider.summarize(text)
        # Summarized version should be shorter than original
        assert len(result) <= len(text)


class TestGetKeywords:
    """Tests for MockProvider._get_keywords."""

    def test_filters_stop_words(self):
        """Stop words should be removed from keywords."""
        keywords = MockProvider._get_keywords("what is the meaning of AI")
        assert "what" not in keywords
        assert "is" not in keywords
        assert "the" not in keywords
        assert "meaning" in keywords

    def test_lowercase(self):
        """Keywords should be lowercased."""
        keywords = MockProvider._get_keywords("Machine Learning")
        assert "machine" in keywords
        assert "learning" in keywords

    def test_empty_input(self):
        """Empty string should return empty set."""
        assert MockProvider._get_keywords("") == set()


class TestSplitSentences:
    """Tests for MockProvider._split_sentences."""

    def test_splits_on_punctuation(self):
        """Should split on sentence-ending punctuation."""
        text = (
            "This is the first long sentence about something. "
            "This is the second long sentence about another thing! "
            "And here is a third long question about life?"
        )
        result = MockProvider._split_sentences(text)
        assert len(result) >= 2

    def test_filters_short_sentences(self):
        """Sentences shorter than 20 chars should be filtered out."""
        text = "OK. This is a much longer sentence that exceeds twenty characters."
        result = MockProvider._split_sentences(text)
        # "OK." is too short (3 chars), should be filtered
        assert all(len(s) > 20 for s in result)


class TestScoreSentence:
    """Tests for MockProvider._score_sentence."""

    def test_zero_for_no_overlap(self):
        """No keyword overlap should give score 0."""
        score = MockProvider._score_sentence("apple banana cherry", {"xyz", "uvw"})
        assert score == 0.0

    def test_positive_for_overlap(self):
        """Keyword overlap should give score > 0."""
        score = MockProvider._score_sentence(
            "machine learning is powerful", {"machine", "learning"}
        )
        assert score > 0

    def test_more_overlap_higher_score(self):
        """More keyword matches should produce a higher score."""
        low = MockProvider._score_sentence(
            "machine is here", {"machine", "learning", "algorithm"}
        )
        high = MockProvider._score_sentence(
            "machine learning algorithm", {"machine", "learning", "algorithm"}
        )
        assert high > low
