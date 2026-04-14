"""Extractive mock provider — works without any API key."""

from __future__ import annotations

import re

from docmind_ai.ai.base import BaseProvider


class MockProvider(BaseProvider):
    """Extractive Q&A provider that finds answers in context chunks.

    Uses keyword matching and sentence scoring to find the most
    relevant sentences from the context. No API key needed.
    """

    @property
    def name(self) -> str:
        return "Mock Provider (Extractive)"

    def is_available(self) -> bool:
        return True

    def generate_answer(
        self,
        question: str,
        context_chunks: list[str],
        conversation_history: str = "",
    ) -> str:
        if not context_chunks:
            return (
                "I couldn't find any relevant information in the "
                "uploaded documents to answer this question."
            )

        # Score sentences by relevance to the question
        q_words = self._get_keywords(question)
        scored: list[tuple[str, float]] = []

        for chunk in context_chunks:
            sentences = self._split_sentences(chunk)
            for sentence in sentences:
                score = self._score_sentence(sentence, q_words)
                if score > 0:
                    scored.append((sentence, score))

        if not scored:
            # Fallback: return first chunk sentences
            first_chunk = context_chunks[0]
            sentences = self._split_sentences(first_chunk)
            return " ".join(sentences[:3])

        # Sort by score and take top sentences
        scored.sort(key=lambda x: x[1], reverse=True)
        top = scored[:4]

        # Build answer
        answer_parts = [s for s, _ in top]
        answer = " ".join(answer_parts)

        # Add confidence note
        if scored[0][1] >= 3.0:
            prefix = "Based on the documents: "
        elif scored[0][1] >= 1.5:
            prefix = "The documents suggest: "
        else:
            prefix = (
                "I found some potentially relevant information: "
            )

        return prefix + answer

    def summarize(self, text: str) -> str:
        sentences = self._split_sentences(text)
        if len(sentences) <= 3:
            return text
        # Return first and last sentence + middle key sentence
        return f"{sentences[0]} {sentences[len(sentences) // 2]} {sentences[-1]}"

    @staticmethod
    def _get_keywords(text: str) -> set[str]:
        """Extract meaningful keywords from text."""
        stop = {
            "what", "who", "where", "when", "why", "how", "is",
            "are", "was", "were", "do", "does", "did", "the", "a",
            "an", "in", "on", "at", "to", "for", "of", "and", "or",
            "it", "this", "that", "with", "from", "by", "about",
            "can", "could", "would", "should", "will", "which",
            "there", "their", "they", "them", "has", "have", "had",
            "been", "be", "not", "but", "if", "than", "then", "so",
            "my", "your", "our", "its", "me", "tell", "explain",
            "describe", "give", "many", "much", "some", "any",
        }
        words = set(re.findall(r"\b\w+\b", text.lower()))
        return words - stop

    @staticmethod
    def _split_sentences(text: str) -> list[str]:
        """Split text into sentences."""
        sentences = re.split(r"(?<=[.!?])\s+", text)
        return [s.strip() for s in sentences if len(s.strip()) > 20]

    @staticmethod
    def _score_sentence(
        sentence: str, keywords: set[str]
    ) -> float:
        """Score a sentence by keyword overlap."""
        s_words = set(sentence.lower().split())
        overlap = s_words & keywords
        if not overlap:
            return 0.0
        # Bonus for more keywords + prefer longer sentences
        return len(overlap) + len(overlap) / max(len(keywords), 1)
