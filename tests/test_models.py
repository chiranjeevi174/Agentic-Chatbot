"""Tests for chat model configuration and deterministic invocation."""

from unittest.mock import MagicMock, patch

import pytest
from langchain_core.messages import AIMessage, HumanMessage
from pydantic import SecretStr

from src.langgraphagenticai.config.settings import ConfigurationError
from src.langgraphagenticai.LLMS.groqllm import GroqLLM


def test_deterministic_fake_model_invocation(fake_llm):
    """Verify deterministic fake model produces expected AIMessage without paid API calls."""
    response = fake_llm.invoke([HumanMessage(content="Hello world")])
    assert isinstance(response, AIMessage)
    assert response.content == "This is a deterministic assistant answer."


def test_groq_llm_with_explicit_key():
    """Verify GroqLLM constructs ChatGroq when key is provided via user controls."""
    controls = {
        "GROQ_API_KEY": "gsk_mock_valid_key_1234567890",
        "selected_groq_model": "llama-3.3-70b-versatile",
    }
    groq_llm = GroqLLM(user_contols_input=controls)
    assert groq_llm.get_api_key() == "gsk_mock_valid_key_1234567890"

    with patch("src.langgraphagenticai.LLMS.groqllm.ChatGroq") as mock_chatgroq:
        mock_instance = MagicMock()
        mock_chatgroq.return_value = mock_instance

        model = groq_llm.get_llm_model()
        assert model == mock_instance
        mock_chatgroq.assert_called_once_with(
            api_key=SecretStr("gsk_mock_valid_key_1234567890"),
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            streaming=True,
            callbacks=None,
        )


def test_groq_llm_missing_key_raises_configuration_error(clean_env):
    """Verify missing credentials raise ConfigurationError BEFORE model construction."""
    groq_llm = GroqLLM(user_contols_input={"GROQ_API_KEY": ""})
    with pytest.raises(ConfigurationError) as exc_info:
        groq_llm.get_llm_model()

    assert "GROQ_API_KEY is missing" in str(exc_info.value)
