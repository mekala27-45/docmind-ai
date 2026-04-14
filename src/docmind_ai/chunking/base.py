"""Base chunker and chunking router."""

from __future__ import annotations

from abc import ABC, abstractmethod

from docmind_ai.core.models import Chunk, ParsedDocument


class BaseChunker(ABC):
    """Abstract base class for chunking strategies."""

    strategy_name: str = "base"

    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    @abstractmethod
    def chunk(self, document: ParsedDocument) -> list[Chunk]:
        """Split a document into chunks."""

    def _make_chunk(
        self,
        text: str,
        doc: ParsedDocument,
        index: int,
        page: int | None = None,
        section: str | None = None,
    ) -> Chunk:
        """Create a Chunk with metadata."""
        return Chunk(
            text=text,
            doc_id=doc.meta.id,
            doc_filename=doc.meta.filename,
            page_number=page,
            section=section,
            chunk_index=index,
            char_count=len(text),
            strategy=self.strategy_name,
        )
