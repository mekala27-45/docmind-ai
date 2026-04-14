"""Sentence-based chunking."""

from __future__ import annotations

from docmind_ai.chunking.base import BaseChunker
from docmind_ai.core.models import Chunk, ParsedDocument
from docmind_ai.utils.text import extract_sentences


class SentenceChunker(BaseChunker):
    """Chunk by grouping sentences until reaching chunk_size."""

    strategy_name = "sentence"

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

        chunks: list[Chunk] = []
        current: list[str] = []
        current_len = 0
        index = 0

        for sentence in sentences:
            sentence_len = len(sentence)

            if current_len + sentence_len > self.chunk_size and current:
                chunk_text = " ".join(current)
                page = self._find_page_for_text(
                    document, chunk_text
                )
                chunks.append(self._make_chunk(
                    text=chunk_text,
                    doc=document,
                    index=index,
                    page=page,
                ))
                index += 1

                # Overlap: keep last sentence(s)
                overlap_sents: list[str] = []
                overlap_len = 0
                for s in reversed(current):
                    if overlap_len + len(s) > self.chunk_overlap:
                        break
                    overlap_sents.insert(0, s)
                    overlap_len += len(s)

                current = overlap_sents
                current_len = overlap_len

            current.append(sentence)
            current_len += sentence_len

        # Final chunk
        if current:
            chunk_text = " ".join(current)
            page = self._find_page_for_text(document, chunk_text)
            chunks.append(self._make_chunk(
                text=chunk_text,
                doc=document,
                index=index,
                page=page,
            ))

        return chunks

    @staticmethod
    def _find_page_for_text(
        doc: ParsedDocument, text: str
    ) -> int | None:
        """Find the page number for a text snippet."""
        snippet = text[:100]
        for block in doc.blocks:
            if snippet in block.text or block.text[:50] in text:
                return block.page_number
        return doc.blocks[0].page_number if doc.blocks else None
