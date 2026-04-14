"""Chunking strategy router."""

from __future__ import annotations

from docmind_ai.chunking.base import BaseChunker
from docmind_ai.chunking.fixed import FixedChunker
from docmind_ai.chunking.recursive import RecursiveChunker
from docmind_ai.chunking.semantic import SemanticChunker
from docmind_ai.chunking.sentence import SentenceChunker
from docmind_ai.core.exceptions import ChunkingError
from docmind_ai.core.models import Chunk, ParsedDocument

CHUNKERS: dict[str, type[BaseChunker]] = {
    "fixed": FixedChunker,
    "sentence": SentenceChunker,
    "recursive": RecursiveChunker,
    "semantic": SemanticChunker,
}


def get_chunker(
    strategy: str = "recursive",
    chunk_size: int = 512,
    chunk_overlap: int = 50,
    **kwargs,
) -> BaseChunker:
    """Get a chunker by strategy name."""
    if strategy not in CHUNKERS:
        raise ChunkingError(
            f"Unknown strategy: {strategy}. "
            f"Available: {list(CHUNKERS.keys())}"
        )
    return CHUNKERS[strategy](
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        **kwargs,
    )


def chunk_document(
    document: ParsedDocument,
    strategy: str = "recursive",
    chunk_size: int = 512,
    chunk_overlap: int = 50,
    **kwargs,
) -> list[Chunk]:
    """Chunk a document using the specified strategy."""
    chunker = get_chunker(strategy, chunk_size, chunk_overlap, **kwargs)
    chunks = chunker.chunk(document)

    # Filter out very small chunks
    min_size = 30
    return [c for c in chunks if len(c.text) >= min_size]


def list_strategies() -> list[str]:
    """List available chunking strategies."""
    return list(CHUNKERS.keys())
