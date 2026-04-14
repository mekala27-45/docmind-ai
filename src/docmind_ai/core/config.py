"""Application configuration."""

from __future__ import annotations

import os
from pathlib import Path

from pydantic import BaseModel
from pydantic_settings import BaseSettings


class EmbeddingConfig(BaseModel):
    """Embedding model configuration."""

    model_name: str = "all-MiniLM-L6-v2"
    dimension: int = 384
    batch_size: int = 64
    max_seq_length: int = 256


class ChunkingConfig(BaseModel):
    """Chunking configuration."""

    strategy: str = "recursive"
    chunk_size: int = 512
    chunk_overlap: int = 50
    min_chunk_size: int = 50


class RetrievalConfig(BaseModel):
    """Retrieval configuration."""

    top_k: int = 5
    min_relevance_score: float = 0.3
    rerank: bool = False


class AIConfig(BaseModel):
    """AI provider configuration."""

    default_provider: str = "mock"
    gemini_model: str = "gemini-2.0-flash"
    temperature: float = 0.2
    max_output_tokens: int = 1024
    rate_limit_rpm: int = 15


class UIConfig(BaseModel):
    """UI configuration."""

    theme: str = "professional"
    max_file_size_mb: int = 50
    max_files: int = 10
    show_citations: bool = True
    show_chunks: bool = True


class AppConfig(BaseSettings):
    """Root application config."""

    embedding: EmbeddingConfig = EmbeddingConfig()
    chunking: ChunkingConfig = ChunkingConfig()
    retrieval: RetrievalConfig = RetrievalConfig()
    ai: AIConfig = AIConfig()
    ui: UIConfig = UIConfig()
    model_config = {"env_prefix": "DOCMIND_"}


def is_demo_mode() -> bool:
    """Check if running in demo mode."""
    if os.getenv("DOCMIND_DEMO_MODE", "").lower() == "true":
        return True
    return not bool(os.getenv("GEMINI_API_KEY"))


def get_project_root() -> Path:
    return Path(__file__).parent.parent.parent.parent


def get_data_dir() -> Path:
    return get_project_root() / "data"


def get_chroma_dir() -> Path:
    return get_data_dir() / "chroma_db"


def get_available_providers() -> list[dict]:
    return [
        {
            "name": "Gemini Flash",
            "key": "gemini",
            "available": bool(os.getenv("GEMINI_API_KEY")),
            "cost": "Free tier (15 RPM)",
        },
        {
            "name": "Mock Provider",
            "key": "mock",
            "available": True,
            "cost": "Free (extractive)",
        },
    ]
