"""Tests for error handling, callbacks, and observability tracking."""

import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import HumanMessage

from src.langgraphagenticai.callbacks.logging_callback import AgentLoggingCallbackHandler
from src.langgraphagenticai.callbacks.observability import configure_observability
from src.langgraphagenticai.graph.graph_builder import GraphBuilder


def test_invalid_usecase_raises_value_error(fake_llm):
    """Verify GraphBuilder raises ValueError for unsupported use cases."""
    builder = GraphBuilder(model=fake_llm)
    with pytest.raises(ValueError) as exc:
        builder.setup_graph("Unsupported Usecase Name")
    assert "Unsupported usecase" in str(exc.value)


def test_callback_handler_tracks_lifecycle():
    """Verify AgentLoggingCallbackHandler logs LLM events without crashing or leaking keys."""
    handler = AgentLoggingCallbackHandler(verbose=True)
    fake_model = FakeListChatModel(responses=["Observed response"], callbacks=[handler])

    response = fake_model.invoke([HumanMessage(content="Test prompt")])
    assert response.content == "Observed response"

    events = handler.get_events()
    event_types = [e["type"] for e in events]
    assert "llm_start" in event_types
    assert "llm_end" in event_types

    # Ensure no secrets leak in logged metadata
    for ev in events:
        for val in ev.values():
            assert "gsk_" not in str(val)
            assert "tvly_" not in str(val)


def test_configure_observability(monkeypatch):
    """Verify observability configuration detects LangSmith settings safely."""
    monkeypatch.setenv("LANGCHAIN_TRACING_V2", "true")
    monkeypatch.setenv("LANGCHAIN_API_KEY", "lsv2_secret_key_12345")

    obs = configure_observability(project_name="TestProject")
    assert obs["langsmith_tracing"] is True
    assert obs["project_name"] == "TestProject"
    assert len(obs["callbacks"]) >= 1
