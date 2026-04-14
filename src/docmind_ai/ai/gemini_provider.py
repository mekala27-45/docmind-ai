"""Google Gemini AI provider for RAG answer generation."""

from __future__ import annotations

import logging
import os

from docmind_ai.ai.base import BaseProvider
from docmind_ai.core.exceptions import ProviderError

logger = logging.getLogger(__name__)

RAG_SYSTEM_PROMPT = (
    "You are a helpful document Q&A assistant. Answer questions "
    "based ONLY on the provided context. If the context doesn't "
    "contain enough information, say so clearly.\n\n"
    "Rules:\n"
    "- Only use information from the context below\n"
    "- Cite specific parts of the context in your answer\n"
    "- Be concise but thorough\n"
    "- If unsure, say 'Based on the available context...'\n"
    "- Never make up information not in the context\n"
)

SUMMARIZE_PROMPT = (
    "Summarize the following text concisely, keeping the key "
    "points and important details:\n\n{text}"
)


class GeminiProvider(BaseProvider):
    """Google Gemini-based answer generation."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str = "gemini-2.0-flash",
        temperature: float = 0.2,
        max_output_tokens: int = 1024,
    ):
        self._api_key = api_key or os.getenv("GEMINI_API_KEY", "")
        self._model_name = model
        self._temperature = temperature
        self._max_output_tokens = max_output_tokens
        self._model = None

    @property
    def name(self) -> str:
        return f"Gemini ({self._model_name})"

    def is_available(self) -> bool:
        return bool(self._api_key)

    def generate_answer(
        self,
        question: str,
        context_chunks: list[str],
        conversation_history: str = "",
    ) -> str:
        if not self.is_available():
            raise ProviderError("Gemini API key not set")

        context = "\n\n---\n\n".join(
            f"[Chunk {i + 1}]: {chunk}"
            for i, chunk in enumerate(context_chunks)
        )

        prompt = (
            f"{RAG_SYSTEM_PROMPT}\n"
            f"CONTEXT:\n{context}\n\n"
        )

        if conversation_history:
            prompt += (
                f"PREVIOUS CONVERSATION:\n"
                f"{conversation_history}\n\n"
            )

        prompt += f"QUESTION: {question}\n\nANSWER:"

        try:
            model = self._get_model()
            response = model.generate_content(
                prompt,
                generation_config={
                    "temperature": self._temperature,
                    "max_output_tokens": self._max_output_tokens,
                },
            )
            return response.text.strip()

        except Exception as e:
            raise ProviderError(f"Gemini generation failed: {e}") from e

    def summarize(self, text: str) -> str:
        if not self.is_available():
            raise ProviderError("Gemini API key not set")

        try:
            model = self._get_model()
            response = model.generate_content(
                SUMMARIZE_PROMPT.format(text=text[:4000]),
                generation_config={
                    "temperature": 0.1,
                    "max_output_tokens": 512,
                },
            )
            return response.text.strip()
        except Exception as e:
            raise ProviderError(f"Summarization failed: {e}") from e

    def _get_model(self):
        """Lazy-load the Gemini model."""
        if self._model is None:
            try:
                import google.generativeai as genai

                genai.configure(api_key=self._api_key)
                self._model = genai.GenerativeModel(self._model_name)
            except ImportError as e:
                raise ProviderError(
                    "google-generativeai is required. "
                    "Install with: pip install google-generativeai"
                ) from e
        return self._model
