"""Tests for credentials validation, sanitization, and security posture."""

import pytest

from src.langgraphagenticai.config.settings import (
    ConfigurationError,
    get_groq_api_key,
    get_tavily_api_key,
    sanitize_secret,
)
from src.langgraphagenticai.tools.search_tool import tavily_search


def test_sanitize_secret_masks_tokens():
    """Verify secrets are masked and empty values return placeholder."""
    assert sanitize_secret(None) == "[NOT_SET]"
    assert sanitize_secret("") == "[NOT_SET]"
    assert sanitize_secret("abcd") == "***"
    assert sanitize_secret("gsk_secret_token_1234") == "***1234"


def test_missing_groq_api_key_raises_configuration_error(clean_env):
    """Verify clear error is raised before constructing Groq models when key is missing."""
    with pytest.raises(ConfigurationError) as exc:
        get_groq_api_key(user_inputs={})
    assert "GROQ_API_KEY is missing" in str(exc.value)


def test_missing_tavily_api_key_raises_configuration_error(clean_env):
    """Verify clear error is raised before executing Tavily search when key is missing."""
    with pytest.raises(ConfigurationError) as exc:
        get_tavily_api_key(user_inputs={})
    assert "TAVILY_API_KEY is missing" in str(exc.value)

    # Calling tool without key should raise ConfigurationError
    with pytest.raises(ConfigurationError):
        tavily_search.invoke({"query": "AI news"})


def test_groq_api_key_from_env(monkeypatch):
    """Verify API key can be retrieved from environment variable."""
    monkeypatch.setenv("GROQ_API_KEY", "gsk_env_key_val_999")
    key = get_groq_api_key(user_inputs={})
    assert key == "gsk_env_key_val_999"


def test_tavily_api_key_from_env(monkeypatch):
    """Verify Tavily key can be retrieved from environment variable."""
    monkeypatch.setenv("TAVILY_API_KEY", "tvly_env_key_val_888")
    key = get_tavily_api_key(user_inputs={})
    assert key == "tvly_env_key_val_888"
