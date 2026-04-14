"""Constants used across DocMind AI."""

from __future__ import annotations

# Supported file types
SUPPORTED_FILE_TYPES = {
    ".pdf": "PDF Document",
    ".docx": "Word Document",
    ".txt": "Plain Text",
    ".md": "Markdown",
}

# Chunking strategies
CHUNKING_STRATEGIES = [
    "fixed",
    "sentence",
    "recursive",
    "semantic",
]

# Default collection name
DEFAULT_COLLECTION = "docmind_docs"

# Embedding dimensions by model
EMBEDDING_DIMENSIONS = {
    "all-MiniLM-L6-v2": 384,
    "all-mpnet-base-v2": 768,
}

# Max tokens per chunk (rough estimate)
MAX_CHUNK_TOKENS = 512

# UI Colors
COLORS = {
    "primary": "#6366F1",
    "secondary": "#8B5CF6",
    "accent": "#EC4899",
    "success": "#10B981",
    "warning": "#F59E0B",
    "error": "#EF4444",
    "bg": "#0F172A",
    "card": "#1E293B",
    "text": "#F1F5F9",
    "muted": "#94A3B8",
}

# Confidence thresholds
CONFIDENCE_HIGH = 0.75
CONFIDENCE_MEDIUM = 0.5
CONFIDENCE_LOW = 0.25
