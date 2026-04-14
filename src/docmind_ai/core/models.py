"""Pydantic domain models for DocMind AI."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class DocumentMeta(BaseModel):
    """Metadata about an uploaded document."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    filename: str
    file_type: str
    page_count: int = 0
    char_count: int = 0
    word_count: int = 0
    file_size_bytes: int = 0
    uploaded_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class TextBlock(BaseModel):
    """A block of text extracted from a document."""

    text: str
    page_number: int | None = None
    section: str | None = None
    block_type: str = "paragraph"  # paragraph, heading, table, list


class ParsedDocument(BaseModel):
    """A fully parsed document with text blocks."""

    meta: DocumentMeta
    blocks: list[TextBlock] = Field(default_factory=list)
    full_text: str = ""

    @property
    def is_empty(self) -> bool:
        return len(self.full_text.strip()) == 0


class Chunk(BaseModel):
    """A chunk of text for embedding and retrieval."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    text: str
    doc_id: str
    doc_filename: str = ""
    page_number: int | None = None
    section: str | None = None
    chunk_index: int = 0
    char_count: int = 0
    token_count: int = 0
    strategy: str = "fixed"

    def model_post_init(self, __context: Any) -> None:
        if self.char_count == 0:
            self.char_count = len(self.text)


class RetrievedChunk(BaseModel):
    """A chunk returned from similarity search."""

    chunk: Chunk
    score: float = 0.0
    rank: int = 0


class Citation(BaseModel):
    """A citation linking an answer to a source chunk."""

    doc_filename: str
    page_number: int | None = None
    section: str | None = None
    text_snippet: str = ""
    relevance_score: float = 0.0


class Answer(BaseModel):
    """A complete answer to a user question."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    question: str
    answer_text: str
    citations: list[Citation] = Field(default_factory=list)
    confidence: float = 0.0
    model_used: str = ""
    retrieval_time_ms: float = 0.0
    generation_time_ms: float = 0.0
    chunks_retrieved: int = 0
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @property
    def total_time_ms(self) -> float:
        return self.retrieval_time_ms + self.generation_time_ms


class ConversationTurn(BaseModel):
    """A single turn in a conversation."""

    role: str  # user, assistant
    content: str
    answer: Answer | None = None
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class CollectionStats(BaseModel):
    """Statistics about a document collection."""

    total_documents: int = 0
    total_chunks: int = 0
    total_pages: int = 0
    total_words: int = 0
    avg_chunk_size: float = 0.0
    file_types: dict[str, int] = Field(default_factory=dict)
    documents: list[DocumentMeta] = Field(default_factory=list)


class SampleDoc(BaseModel):
    """A built-in sample document for demo mode."""

    name: str
    display_name: str
    description: str
    filename: str
    icon: str = "\U0001f4c4"
