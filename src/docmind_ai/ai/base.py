"""Abstract base class for AI providers."""

from __future__ import annotations

from abc import ABC, abstractmethod


class BaseProvider(ABC):
    """Base class for answer generation providers."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Provider name."""

    @abstractmethod
    def is_available(self) -> bool:
        """Check if this provider is usable."""

    @abstractmethod
    def generate_answer(
        self,
        question: str,
        context_chunks: list[str],
        conversation_history: str = "",
    ) -> str:
        """Generate an answer from question and context chunks."""

    @abstractmethod
    def summarize(self, text: str) -> str:
        """Summarize a piece of text."""
