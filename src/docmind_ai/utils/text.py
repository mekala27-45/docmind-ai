"""Text processing utilities."""

from __future__ import annotations

import re


def clean_text(text: str) -> str:
    """Clean extracted text — normalize whitespace, remove control chars."""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" {2,}", " ", text)
    return text.strip()


def count_words(text: str) -> int:
    """Count words in text."""
    return len(text.split())


def count_tokens_approx(text: str) -> int:
    """Approximate token count (1 token ≈ 4 chars for English)."""
    return max(1, len(text) // 4)


def truncate(text: str, max_length: int = 200) -> str:
    """Truncate text with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def extract_sentences(text: str) -> list[str]:
    """Split text into sentences."""
    pattern = r"(?<=[.!?])\s+(?=[A-Z])"
    sentences = re.split(pattern, text)
    return [s.strip() for s in sentences if s.strip()]


def format_file_size(bytes_: int) -> str:
    """Format file size to human-readable."""
    if bytes_ < 1024:
        return f"{bytes_} B"
    if bytes_ < 1024 * 1024:
        return f"{bytes_ / 1024:.1f} KB"
    return f"{bytes_ / (1024 * 1024):.1f} MB"


def highlight_text(text: str, query: str) -> str:
    """Wrap query terms in bold markers for display."""
    words = query.lower().split()
    result = text
    for word in words:
        if len(word) < 3:
            continue
        pattern = re.compile(re.escape(word), re.IGNORECASE)
        result = pattern.sub(lambda m: f"**{m.group()}**", result)
    return result
