# ============================================================================
# DocMind AI — Multi-stage Docker build for HuggingFace Spaces
# ============================================================================

# --------------- Build stage ---------------
FROM python:3.12-slim AS builder

RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc build-essential && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy dependency metadata + version file first (better layer caching)
COPY pyproject.toml README.md ./
COPY src/docmind_ai/__init__.py ./src/docmind_ai/__init__.py

# Install the package with the streamlit extra
RUN pip install ".[streamlit]" --no-cache-dir

# --------------- Runtime stage ---------------
FROM python:3.12-slim

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy dependency metadata (needed for package resolution)
COPY pyproject.toml README.md ./

# Copy application source
COPY src/ ./src/
COPY app/ ./app/
COPY data/ ./data/
COPY .streamlit/ ./.streamlit/

# Install the package itself (metadata only, deps already cached)
RUN pip install ".[streamlit]" --no-cache-dir

# Create non-root user
RUN useradd --create-home appuser && \
    chown -R appuser:appuser /app
USER appuser

# Environment variables
ENV PYTHONUNBUFFERED=1 \
    DOCMIND_DEMO_MODE=true \
    STREAMLIT_THEME_BASE=dark

EXPOSE 7860

HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD curl --fail http://localhost:7860/_stcore/health || exit 1

CMD ["streamlit", "run", "app/streamlit_app.py", \
     "--server.port=7860", \
     "--server.address=0.0.0.0", \
     "--server.headless=true"]
