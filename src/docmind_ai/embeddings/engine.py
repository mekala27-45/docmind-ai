"""Embedding engine using sentence-transformers."""

from __future__ import annotations

import logging
from typing import Any

import numpy as np

from docmind_ai.core.exceptions import EmbeddingError

logger = logging.getLogger(__name__)

# Global model cache
_model_cache: dict[str, Any] = {}


class EmbeddingEngine:
    """Generate embeddings using sentence-transformers."""

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        batch_size: int = 64,
    ):
        self.model_name = model_name
        self.batch_size = batch_size
        self._model = None

    @property
    def model(self):
        """Lazy-load the model."""
        if self._model is None:
            self._model = self._load_model()
        return self._model

    @property
    def dimension(self) -> int:
        """Get embedding dimension."""
        dims = {
            "all-MiniLM-L6-v2": 384,
            "all-mpnet-base-v2": 768,
        }
        return dims.get(self.model_name, 384)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a list of texts."""
        if not texts:
            return []

        try:
            all_embeddings: list[list[float]] = []

            for i in range(0, len(texts), self.batch_size):
                batch = texts[i: i + self.batch_size]
                embeddings = self.model.encode(
                    batch,
                    show_progress_bar=False,
                    convert_to_numpy=True,
                    normalize_embeddings=True,
                )
                # Convert numpy to list
                for emb in embeddings:
                    all_embeddings.append(emb.tolist())

            return all_embeddings

        except Exception as e:
            raise EmbeddingError(
                f"Failed to generate embeddings: {e}"
            ) from e

    def embed_query(self, query: str) -> list[float]:
        """Generate embedding for a single query."""
        result = self.embed_texts([query])
        return result[0] if result else []

    def similarity(
        self, emb_a: list[float], emb_b: list[float]
    ) -> float:
        """Compute cosine similarity between two embeddings."""
        a = np.array(emb_a)
        b = np.array(emb_b)
        dot = np.dot(a, b)
        norm = np.linalg.norm(a) * np.linalg.norm(b)
        if norm == 0:
            return 0.0
        return float(dot / norm)

    def _load_model(self):
        """Load the sentence-transformers model."""
        if self.model_name in _model_cache:
            return _model_cache[self.model_name]

        try:
            from sentence_transformers import SentenceTransformer

            logger.info("Loading embedding model: %s", self.model_name)
            model = SentenceTransformer(self.model_name)
            _model_cache[self.model_name] = model
            return model
        except ImportError as e:
            raise EmbeddingError(
                "sentence-transformers is required. "
                "Install with: pip install sentence-transformers"
            ) from e
        except Exception as e:
            raise EmbeddingError(
                f"Failed to load model {self.model_name}: {e}"
            ) from e
