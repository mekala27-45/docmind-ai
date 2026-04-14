"""Tests for application configuration in docmind_ai.core.config."""

from __future__ import annotations

from docmind_ai.core.config import AppConfig, get_available_providers, is_demo_mode


class TestIsDemoMode:
    """Tests for is_demo_mode function."""

    def test_returns_true_when_no_gemini_key(self, monkeypatch):
        """Should return True when GEMINI_API_KEY is not set."""
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
        monkeypatch.delenv("DOCMIND_DEMO_MODE", raising=False)
        assert is_demo_mode() is True

    def test_returns_false_when_gemini_key_set(self, monkeypatch):
        """Should return False when GEMINI_API_KEY is present."""
        monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
        monkeypatch.delenv("DOCMIND_DEMO_MODE", raising=False)
        assert is_demo_mode() is False

    def test_returns_true_when_demo_mode_env_true(self, monkeypatch):
        """Should return True when DOCMIND_DEMO_MODE=true, even with API key."""
        monkeypatch.setenv("DOCMIND_DEMO_MODE", "true")
        monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
        assert is_demo_mode() is True

    def test_returns_false_when_demo_mode_env_false(self, monkeypatch):
        """DOCMIND_DEMO_MODE=false should fall through to API key check."""
        monkeypatch.setenv("DOCMIND_DEMO_MODE", "false")
        monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
        assert is_demo_mode() is False


class TestAppConfig:
    """Tests for AppConfig defaults."""

    def test_default_chunking(self):
        """Default chunking config should use recursive strategy."""
        cfg = AppConfig()
        assert cfg.chunking.strategy == "recursive"
        assert cfg.chunking.chunk_size == 512
        assert cfg.chunking.chunk_overlap == 50

    def test_default_embedding(self):
        """Default embedding config should use MiniLM model."""
        cfg = AppConfig()
        assert cfg.embedding.model_name == "all-MiniLM-L6-v2"
        assert cfg.embedding.dimension == 384

    def test_default_retrieval(self):
        """Default retrieval config should have top_k=5."""
        cfg = AppConfig()
        assert cfg.retrieval.top_k == 5
        assert cfg.retrieval.min_relevance_score == 0.3

    def test_default_ai(self):
        """Default AI config should use mock provider."""
        cfg = AppConfig()
        assert cfg.ai.default_provider == "mock"
        assert cfg.ai.temperature == 0.2

    def test_default_ui(self):
        """Default UI config should have max_file_size_mb=50."""
        cfg = AppConfig()
        assert cfg.ui.max_file_size_mb == 50
        assert cfg.ui.show_citations is True


class TestGetAvailableProviders:
    """Tests for get_available_providers."""

    def test_returns_two_providers(self):
        """Should always return exactly two providers."""
        providers = get_available_providers()
        assert len(providers) == 2

    def test_provider_keys(self):
        """Provider dicts should have required keys."""
        providers = get_available_providers()
        for p in providers:
            assert "name" in p
            assert "key" in p
            assert "available" in p

    def test_mock_always_available(self):
        """Mock provider should always be available."""
        providers = get_available_providers()
        mock = [p for p in providers if p["key"] == "mock"]
        assert len(mock) == 1
        assert mock[0]["available"] is True
