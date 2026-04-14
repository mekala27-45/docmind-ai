"""Custom exceptions for DocMind AI."""

from __future__ import annotations


class DocMindError(Exception):
    """Base exception for DocMind AI."""


class ParsingError(DocMindError):
    """Error parsing a document."""


class UnsupportedFormatError(DocMindError):
    """Unsupported file format."""


class ChunkingError(DocMindError):
    """Error chunking a document."""


class EmbeddingError(DocMindError):
    """Error generating embeddings."""


class RetrievalError(DocMindError):
    """Error retrieving chunks."""


class GenerationError(DocMindError):
    """Error generating an answer."""


class ProviderError(DocMindError):
    """Error with an AI provider."""


class CollectionError(DocMindError):
    """Error with a vector collection."""
