"""Main RAG pipeline — orchestrates retrieval and generation."""

from __future__ import annotations

import logging

from docmind_ai.ai.base import BaseProvider
from docmind_ai.ai.mock_provider import MockProvider
from docmind_ai.core.models import Answer, Citation, RetrievedChunk
from docmind_ai.retrieval.vector_store import VectorStore
from docmind_ai.utils.text import truncate
from docmind_ai.utils.timing import timer

logger = logging.getLogger(__name__)


class RAGPipeline:
    """End-to-end RAG pipeline: retrieve → generate → cite."""

    def __init__(
        self,
        vector_store: VectorStore,
        provider: BaseProvider | None = None,
        top_k: int = 5,
        min_relevance: float = 0.3,
    ):
        self.store = vector_store
        self.provider = provider or MockProvider()
        self.top_k = top_k
        self.min_relevance = min_relevance
        self._conversation: list[str] = []

    def ask(
        self,
        question: str,
        doc_filter: str | None = None,
    ) -> Answer:
        """Ask a question and get an answer with citations."""

        # 1. Retrieve relevant chunks
        with timer() as retrieval_t:
            retrieved = self.store.search(
                query=question,
                top_k=self.top_k,
                min_score=self.min_relevance,
                doc_filter=doc_filter,
            )

        if not retrieved:
            return Answer(
                question=question,
                answer_text=(
                    "I couldn't find any relevant information in the "
                    "uploaded documents. Try rephrasing your question "
                    "or uploading more relevant documents."
                ),
                confidence=0.0,
                model_used=self.provider.name,
                retrieval_time_ms=retrieval_t["ms"],
            )

        # 2. Build context from retrieved chunks
        context_chunks = [rc.chunk.text for rc in retrieved]
        conversation_str = "\n".join(self._conversation[-6:])

        # 3. Generate answer
        with timer() as gen_t:
            try:
                answer_text = self.provider.generate_answer(
                    question=question,
                    context_chunks=context_chunks,
                    conversation_history=conversation_str,
                )
            except Exception as e:
                logger.warning(
                    "Provider failed: %s, falling back to mock", e
                )
                fallback = MockProvider()
                answer_text = fallback.generate_answer(
                    question=question,
                    context_chunks=context_chunks,
                )

        # 4. Build citations
        citations = self._build_citations(retrieved)

        # 5. Calculate confidence
        confidence = self._calculate_confidence(retrieved)

        # 6. Update conversation memory
        self._conversation.append(f"User: {question}")
        self._conversation.append(
            f"Assistant: {truncate(answer_text, 200)}"
        )

        return Answer(
            question=question,
            answer_text=answer_text,
            citations=citations,
            confidence=confidence,
            model_used=self.provider.name,
            retrieval_time_ms=round(retrieval_t["ms"], 2),
            generation_time_ms=round(gen_t["ms"], 2),
            chunks_retrieved=len(retrieved),
        )

    def clear_conversation(self) -> None:
        """Reset conversation history."""
        self._conversation.clear()

    @staticmethod
    def _build_citations(
        retrieved: list[RetrievedChunk],
    ) -> list[Citation]:
        """Build citations from retrieved chunks."""
        citations = []
        seen_docs: set[str] = set()

        for rc in retrieved:
            key = f"{rc.chunk.doc_filename}:{rc.chunk.page_number}"
            if key in seen_docs:
                continue
            seen_docs.add(key)

            citations.append(Citation(
                doc_filename=rc.chunk.doc_filename,
                page_number=rc.chunk.page_number,
                section=rc.chunk.section,
                text_snippet=truncate(rc.chunk.text, 150),
                relevance_score=rc.score,
            ))

        return citations[:5]

    @staticmethod
    def _calculate_confidence(
        retrieved: list[RetrievedChunk],
    ) -> float:
        """Calculate answer confidence from retrieval scores."""
        if not retrieved:
            return 0.0

        scores = [rc.score for rc in retrieved]
        top_score = max(scores)
        avg_score = sum(scores) / len(scores)

        # Weighted: 60% top score + 40% average
        return round(0.6 * top_score + 0.4 * avg_score, 3)
