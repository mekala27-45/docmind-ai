"""Fixed-size character chunking."""

from __future__ import annotations

from docmind_ai.chunking.base import BaseChunker
from docmind_ai.core.models import Chunk, ParsedDocument


class FixedChunker(BaseChunker):
    """Split text into fixed-size character chunks with overlap."""

    strategy_name = "fixed"

    def chunk(self, document: ParsedDocument) -> list[Chunk]:
        text = document.full_text
        if not text.strip():
            return []

        chunks: list[Chunk] = []
        start = 0
        index = 0

        while start < len(text):
            end = start + self.chunk_size
            chunk_text = text[start:end].strip()

            if chunk_text:
                # Find the page number for this position
                page = self._find_page(document, start)
                chunks.append(self._make_chunk(
                    text=chunk_text,
                    doc=document,
                    index=index,
                    page=page,
                ))
                index += 1

            start = end - self.chunk_overlap
            if start >= len(text):
                break

        return chunks

    @staticmethod
    def _find_page(doc: ParsedDocument, char_pos: int) -> int | None:
        """Find which page a character position belongs to."""
        pos = 0
        for block in doc.blocks:
            pos += len(block.text) + 2  # +2 for \n\n separator
            if pos >= char_pos:
                return block.page_number
        return doc.blocks[-1].page_number if doc.blocks else None
