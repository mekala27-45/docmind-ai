"""Semantic chunking — group sentences by topic similarity."""

from __future__ import annotations

import logging

from docmind_ai.chunking.base import BaseChunker
from docmind_ai.core.models import Chunk, ParsedDocument
from docmind_ai.utils.text import extract_sentences

logger = logging.getLogger(__name__)


class SemanticChunker(BaseChunker):
    """Group sentences into chunks based on semantic boundaries.

    Uses a simple heuristic: detect topic shifts by checking word
    overlap between consecutive sentences. When overlap drops below
    a threshold, start a new chunk.
    """

    strategy_name = "semantic"

    def __init__(
        self,
        chunk_size: int = 512,
        chunk_overlap: int = 50,
        similarity_threshold: float = 0.2,
    ):
        super().__init__(chunk_size, chunk_overlap)
        self.similarity_threshold = similarity_threshold

    def chunk(self, document: ParsedDocument) -> list[Chunk]:
        if not document.full_text.strip():
            return []

        sentences = extract_sentences(document.full_text)
        if not sentences:
            return [self._make_chunk(
                text=document.full_text,
                doc=document,
                index=0,
            )]

        groups = self._group_by_similarity(sentences)

        chunks: list[Chunk] = []
        for i, group in enumerate(groups):
            text = " ".join(group)
            page = self._find_page(document, text)
            chunks.append(self._make_chunk(
                text=text,
                doc=document,
                index=i,
                page=page,
            ))

        return chunks

    def _group_by_similarity(
        self, sentences: list[str]
    ) -> list[list[str]]:
        """Group sentences by topic similarity."""
        groups: list[list[str]] = []
        current: list[str] = [sentences[0]]
        current_len = len(sentences[0])

        for i in range(1, len(sentences)):
            prev = sentences[i - 1]
            curr = sentences[i]

            # Check if adding would exceed size
            if current_len + len(curr) > self.chunk_size:
                groups.append(current)
                current = [curr]
                current_len = len(curr)
                continue

            # Check word overlap similarity
            sim = self._word_overlap(prev, curr)
            if sim < self.similarity_threshold:
                # Topic shift — start new group if big enough
                if current_len >= self.chunk_size // 3:
                    groups.append(current)
                    current = [curr]
                    current_len = len(curr)
                    continue

            current.append(curr)
            current_len += len(curr)

        if current:
            groups.append(current)

        return groups

    @staticmethod
    def _word_overlap(text_a: str, text_b: str) -> float:
        """Compute word overlap ratio between two texts."""
        words_a = set(text_a.lower().split())
        words_b = set(text_b.lower().split())

        if not words_a or not words_b:
            return 0.0

        overlap = words_a & words_b
        # Remove common stop words from overlap count
        stop = {"the", "a", "an", "is", "are", "was", "were", "in",
                "on", "at", "to", "for", "of", "and", "or", "it"}
        meaningful = overlap - stop

        total = min(len(words_a - stop), len(words_b - stop))
        if total == 0:
            return 0.0
        return len(meaningful) / total

    @staticmethod
    def _find_page(doc: ParsedDocument, text: str) -> int | None:
        snippet = text[:80]
        for block in doc.blocks:
            if snippet in block.text or block.text[:50] in text:
                return block.page_number
        return doc.blocks[0].page_number if doc.blocks else None
