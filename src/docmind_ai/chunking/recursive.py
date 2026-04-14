"""Recursive text splitting — splits by paragraphs, then sentences."""

from __future__ import annotations

from docmind_ai.chunking.base import BaseChunker
from docmind_ai.core.models import Chunk, ParsedDocument


class RecursiveChunker(BaseChunker):
    """Recursively split text: paragraphs → sentences → fixed."""

    strategy_name = "recursive"

    SEPARATORS = ["\n\n", "\n", ". ", " "]

    def chunk(self, document: ParsedDocument) -> list[Chunk]:
        if not document.full_text.strip():
            return []

        raw_chunks = self._split_recursive(
            document.full_text, self.SEPARATORS
        )

        chunks: list[Chunk] = []
        for i, text in enumerate(raw_chunks):
            page = self._find_page(document, text)
            chunks.append(self._make_chunk(
                text=text,
                doc=document,
                index=i,
                page=page,
            ))

        return chunks

    def _split_recursive(
        self, text: str, separators: list[str]
    ) -> list[str]:
        """Recursively split text using separators in priority order."""
        if len(text) <= self.chunk_size:
            return [text.strip()] if text.strip() else []

        if not separators:
            # Last resort: fixed split
            return self._fixed_split(text)

        sep = separators[0]
        parts = text.split(sep)

        result: list[str] = []
        current = ""

        for part in parts:
            candidate = (current + sep + part).strip() if current else part
            if len(candidate) <= self.chunk_size:
                current = candidate
            else:
                if current:
                    result.append(current.strip())
                # If single part is too long, split with next separator
                if len(part) > self.chunk_size:
                    sub = self._split_recursive(
                        part, separators[1:]
                    )
                    result.extend(sub)
                    current = ""
                else:
                    current = part

        if current.strip():
            result.append(current.strip())

        return [r for r in result if r]

    def _fixed_split(self, text: str) -> list[str]:
        """Fixed-size split as final fallback."""
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            start = end - self.chunk_overlap
        return chunks

    @staticmethod
    def _find_page(doc: ParsedDocument, text: str) -> int | None:
        snippet = text[:80]
        for block in doc.blocks:
            if snippet in block.text or block.text[:50] in text:
                return block.page_number
        return doc.blocks[0].page_number if doc.blocks else None
