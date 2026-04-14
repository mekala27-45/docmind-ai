"""Tests for custom exceptions in docmind_ai.core.exceptions."""

from __future__ import annotations

import pytest

from docmind_ai.core.exceptions import (
    ChunkingError,
    CollectionError,
    DocMindError,
    EmbeddingError,
    GenerationError,
    ParsingError,
    ProviderError,
    RetrievalError,
    UnsupportedFormatError,
)


class TestExceptionHierarchy:
    """All custom exceptions should inherit from DocMindError."""

    @pytest.mark.parametrize(
        "exc_class",
        [
            ParsingError,
            UnsupportedFormatError,
            ChunkingError,
            EmbeddingError,
            RetrievalError,
            GenerationError,
            ProviderError,
            CollectionError,
        ],
    )
    def test_inherits_from_docmind_error(self, exc_class: type):
        """Each exception should be a subclass of DocMindError."""
        assert issubclass(exc_class, DocMindError)

    @pytest.mark.parametrize(
        "exc_class",
        [
            DocMindError,
            ParsingError,
            UnsupportedFormatError,
            ChunkingError,
            EmbeddingError,
            RetrievalError,
            GenerationError,
            ProviderError,
            CollectionError,
        ],
    )
    def test_inherits_from_exception(self, exc_class: type):
        """All should also be subclasses of the built-in Exception."""
        assert issubclass(exc_class, Exception)

    @pytest.mark.parametrize(
        "exc_class",
        [
            ParsingError,
            UnsupportedFormatError,
            ChunkingError,
            EmbeddingError,
            RetrievalError,
            GenerationError,
            ProviderError,
            CollectionError,
        ],
    )
    def test_can_be_raised_and_caught(self, exc_class: type):
        """Each exception should be raisable and catchable as DocMindError."""
        with pytest.raises(DocMindError):
            raise exc_class("test error message")
