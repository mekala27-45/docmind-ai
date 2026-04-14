"""Tests for text utility functions in docmind_ai.utils.text."""

from __future__ import annotations

import pytest

from docmind_ai.utils.text import (
    clean_text,
    count_tokens_approx,
    count_words,
    extract_sentences,
    format_file_size,
    highlight_text,
    truncate,
)

# ---------------------------------------------------------------------------
# clean_text
# ---------------------------------------------------------------------------

class TestCleanText:
    """Tests for clean_text."""

    def test_removes_control_characters(self):
        """Control chars (0x00-0x08, etc.) should be stripped."""
        dirty = "Hello\x00 World\x07!"
        result = clean_text(dirty)
        assert "\x00" not in result
        assert "\x07" not in result
        assert "Hello World!" == result

    def test_normalizes_multiple_newlines(self):
        """Three or more newlines should collapse to two."""
        text = "Para1\n\n\n\nPara2"
        result = clean_text(text)
        assert "\n\n\n" not in result
        assert "Para1\n\nPara2" == result

    def test_normalizes_multiple_spaces(self):
        """Multiple spaces should collapse to one."""
        text = "Hello    world"
        assert clean_text(text) == "Hello world"

    def test_strips_leading_trailing_whitespace(self):
        """Leading/trailing whitespace should be removed."""
        assert clean_text("  hello  ") == "hello"

    def test_empty_string(self):
        """Empty input should return empty string."""
        assert clean_text("") == ""

    def test_preserves_normal_text(self):
        """Normal text without issues should pass through."""
        text = "This is normal text."
        assert clean_text(text) == text


# ---------------------------------------------------------------------------
# count_words
# ---------------------------------------------------------------------------

class TestCountWords:
    """Tests for count_words."""

    def test_basic_counting(self):
        """Should count whitespace-separated words."""
        assert count_words("one two three") == 3

    def test_empty_string(self):
        """Empty string should return 0."""
        assert count_words("") == 0

    def test_single_word(self):
        """Single word should return 1."""
        assert count_words("hello") == 1

    def test_extra_whitespace(self):
        """Multiple spaces should not inflate count."""
        assert count_words("a  b  c") == 3


# ---------------------------------------------------------------------------
# count_tokens_approx
# ---------------------------------------------------------------------------

class TestCountTokensApprox:
    """Tests for count_tokens_approx."""

    def test_four_chars_per_token(self):
        """12 chars should give ~3 tokens."""
        assert count_tokens_approx("abcdefghijkl") == 3

    def test_minimum_one(self):
        """Very short text should return at least 1."""
        assert count_tokens_approx("ab") >= 1

    def test_empty_string(self):
        """Empty string should return 1 (max(1, 0))."""
        assert count_tokens_approx("") == 1


# ---------------------------------------------------------------------------
# truncate
# ---------------------------------------------------------------------------

class TestTruncate:
    """Tests for truncate."""

    def test_short_text_unchanged(self):
        """Text shorter than max_length should not change."""
        text = "Short."
        assert truncate(text, max_length=200) == text

    def test_long_text_truncated(self):
        """Text longer than max_length should be cut with '...'."""
        text = "A" * 300
        result = truncate(text, max_length=50)
        assert len(result) == 50
        assert result.endswith("...")

    def test_exact_length_unchanged(self):
        """Text exactly at max_length should not be truncated."""
        text = "A" * 200
        assert truncate(text, max_length=200) == text


# ---------------------------------------------------------------------------
# extract_sentences
# ---------------------------------------------------------------------------

class TestExtractSentences:
    """Tests for extract_sentences."""

    def test_splits_on_period_capital(self):
        """Should split on period followed by space and capital letter."""
        text = "First sentence. Second sentence. Third one."
        result = extract_sentences(text)
        assert len(result) == 3

    def test_splits_on_exclamation(self):
        """Should split on exclamation mark followed by capital."""
        text = "Wow! That is great."
        result = extract_sentences(text)
        assert len(result) == 2

    def test_splits_on_question_mark(self):
        """Should split on question mark followed by capital."""
        text = "What? Really? Yes."
        result = extract_sentences(text)
        assert len(result) == 3

    def test_no_split_without_capital(self):
        """Should not split if no capital letter follows."""
        text = "e.g. some abbreviation"
        result = extract_sentences(text)
        assert len(result) == 1

    def test_empty_string(self):
        """Empty input should return empty list."""
        assert extract_sentences("") == []


# ---------------------------------------------------------------------------
# format_file_size
# ---------------------------------------------------------------------------

class TestFormatFileSize:
    """Tests for format_file_size."""

    @pytest.mark.parametrize(
        "bytes_val, expected",
        [
            (500, "500 B"),
            (0, "0 B"),
            (1023, "1023 B"),
            (1024, "1.0 KB"),
            (2048, "2.0 KB"),
            (1048576, "1.0 MB"),
            (5242880, "5.0 MB"),
        ],
    )
    def test_formatting(self, bytes_val: int, expected: str):
        """File sizes should be formatted with correct unit."""
        assert format_file_size(bytes_val) == expected


# ---------------------------------------------------------------------------
# highlight_text
# ---------------------------------------------------------------------------

class TestHighlightText:
    """Tests for highlight_text."""

    def test_wraps_query_words_in_bold(self):
        """Query words should be wrapped with ** markers."""
        result = highlight_text("Machine learning is powerful", "machine")
        assert "**Machine**" in result

    def test_skips_short_words(self):
        """Words shorter than 3 chars should not be highlighted."""
        result = highlight_text("AI is great", "is AI")
        # "is" (2 chars) should not be wrapped; "great" not in query
        assert "**is**" not in result

    def test_case_insensitive(self):
        """Highlighting should be case-insensitive."""
        result = highlight_text("Python is great", "python")
        assert "**Python**" in result

    def test_no_match(self):
        """If query words are not in text, text should be unchanged."""
        text = "Hello world"
        assert highlight_text(text, "xyz") == text
