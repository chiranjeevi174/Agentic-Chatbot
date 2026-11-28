"""Tests for tool result processing and agent workflow loop."""

from unittest.mock import MagicMock, patch

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from src.langgraphagenticai.graph.graph_builder import GraphBuilder


def test_agent_tool_calling_and_result_processing(tool_calling_fake_llm, mock_tavily_results, monkeypatch):
    """Verify end-to-end agent workflow:
    1. Chatbot node triggers a tool call
    2. ToolNode executes tavily_search and returns a ToolMessage
    3. Chatbot node receives the ToolMessage and returns the final AIMessage
    """
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-test-12345")

    with patch("src.langgraphagenticai.tools.search_tool.TavilyClient") as mock_client_cls:
        mock_client = MagicMock()
        mock_client.search.return_value = mock_tavily_results
        mock_client_cls.return_value = mock_client

        builder = GraphBuilder(model=tool_calling_fake_llm)
        graph = builder.setup_graph("Chatbot With Web")

        initial_state = {"messages": [HumanMessage(content="Search LangChain 2026 features")]}
        final_state = graph.invoke(initial_state)

        messages = final_state["messages"]
        # Workflow should contain: HumanMessage -> AIMessage(tool_call) -> ToolMessage -> AIMessage(final)
        assert len(messages) >= 4

        tool_messages = [m for m in messages if isinstance(m, ToolMessage)]
        assert len(tool_messages) == 1
        assert tool_messages[0].tool_call_id == "call_tavily_test_001"
        assert "LangChain Documentation" in tool_messages[0].content

        final_ai_msg = messages[-1]
        assert isinstance(final_ai_msg, AIMessage)
        assert not final_ai_msg.tool_calls
        assert "LangGraph workflows" in final_ai_msg.content
