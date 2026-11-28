"""Tests for Tavily search tool definition and execution."""

from unittest.mock import MagicMock, patch

from langchain_core.tools import BaseTool

from src.langgraphagenticai.tools.search_tool import (
    create_tool_node,
    get_tools,
    tavily_search,
)


def test_tavily_search_tool_metadata():
    """Verify @tool decoration preserves schema, name, and description."""
    assert isinstance(tavily_search, BaseTool)
    assert tavily_search.name == "tavily_search"
    assert "Search the web" in tavily_search.description
    assert "query" in tavily_search.args


def test_tavily_search_tool_execution(mock_tavily_results, monkeypatch):
    """Verify tavily_search executes properly and formats results with mock client."""
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-test-key-12345")

    with patch("src.langgraphagenticai.tools.search_tool.TavilyClient") as mock_client_cls:
        mock_client = MagicMock()
        mock_client.search.return_value = mock_tavily_results
        mock_client_cls.return_value = mock_client

        output = tavily_search.invoke({"query": "LangGraph"})

        assert "LangChain Documentation" in output
        assert "https://python.langchain.com" in output
        assert "LangGraph StateGraph Overview" in output
        mock_client.search.assert_called_once_with(query="LangGraph", max_results=5)


def test_tavily_search_empty_results(monkeypatch):
    """Verify tool handles empty search results gracefully."""
    monkeypatch.setenv("TAVILY_API_KEY", "tvly-test-key-12345")

    with patch("src.langgraphagenticai.tools.search_tool.TavilyClient") as mock_client_cls:
        mock_client = MagicMock()
        mock_client.search.return_value = {"results": []}
        mock_client_cls.return_value = mock_client

        output = tavily_search.invoke({"query": "nonexistent query xyz"})
        assert "No results found for search query" in output


def test_get_tools_and_create_tool_node():
    """Verify get_tools and create_tool_node instantiate a valid ToolNode."""
    tools = get_tools()
    assert len(tools) == 1
    assert tools[0].name == "tavily_search"

    tool_node = create_tool_node(tools)
    assert hasattr(tool_node, "tools_by_name")
    assert "tavily_search" in tool_node.tools_by_name
