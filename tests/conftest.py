"""Pytest fixtures and deterministic test doubles for Agentic-Chatbot test suite.

All fixtures are deterministic, local, and require zero paid or external API calls.
"""

from typing import Any, Dict, List, Optional

import pytest
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.checkpoint.memory import MemorySaver


class DeterministicToolChatModel(BaseChatModel):
    """Deterministic chat model implementing BaseChatModel that produces
    a sequence of pre-configured AIMessages, including tool calling messages.
    """

    messages_to_return: List[AIMessage]
    index: int = 0

    @property
    def _llm_type(self) -> str:
        return "deterministic-tool-chat-model"

    def bind_tools(self, tools: Any, **kwargs: Any) -> Any:
        """Implements bind_tools for testing tool-calling graphs."""
        return self

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> ChatResult:
        if self.index < len(self.messages_to_return):
            msg = self.messages_to_return[self.index]
            self.index += 1
        else:
            msg = self.messages_to_return[-1]
        generation = ChatGeneration(message=msg)
        return ChatResult(generations=[generation])


@pytest.fixture
def fake_llm() -> FakeListChatModel:
    """Provides a deterministic fake chat model."""
    return FakeListChatModel(responses=["This is a deterministic assistant answer."])


@pytest.fixture
def tool_calling_fake_llm() -> DeterministicToolChatModel:
    """Provides a fake model that first issues a tool call, then generates a final response."""
    tool_call_msg = AIMessage(
        content="",
        tool_calls=[
            {
                "name": "tavily_search",
                "args": {"query": "LangChain 2026 features"},
                "id": "call_tavily_test_001",
            }
        ],
    )
    final_msg = AIMessage(
        content="Based on Tavily search, LangChain provides stateful LangGraph workflows.",
        tool_calls=[],
    )
    return DeterministicToolChatModel(messages_to_return=[tool_call_msg, final_msg])


@pytest.fixture
def mock_tavily_results() -> Dict[str, Any]:
    """Sample Tavily search payload."""
    return {
        "results": [
            {
                "title": "LangChain Documentation",
                "url": "https://python.langchain.com",
                "content": "LangChain is a framework for developing applications powered by LLMs.",
                "published_date": "2026-03-01",
            },
            {
                "title": "LangGraph StateGraph Overview",
                "url": "https://langchain-ai.github.io/langgraph/",
                "content": "LangGraph enables cyclical, multi-agent workflows with state and persistence.",
                "published_date": "2026-03-10",
            },
        ]
    }


@pytest.fixture
def checkpointer() -> MemorySaver:
    """In-memory checkpointer for thread isolation testing."""
    return MemorySaver()


@pytest.fixture
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ensures environment keys are controlled in tests."""
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)
    monkeypatch.delenv("LANGCHAIN_TRACING_V2", raising=False)
    monkeypatch.delenv("LANGCHAIN_API_KEY", raising=False)
