"""Tool definitions and integration for LangGraph agents.

Implements genuine tool execution using Tavily search with secure credential
handling and LangGraph ToolNode compatibility.
"""

from typing import List

from langchain_core.tools import BaseTool, tool
from langgraph.prebuilt import ToolNode
from tavily import TavilyClient

from src.langgraphagenticai.config.settings import get_tavily_api_key


@tool
def tavily_search(query: str) -> str:
    """Search the web for current events, technical documentation, news, and factual information.

    Args:
        query: The search query string.

    Returns:
        Structured text containing search result titles, snippets, and URLs.
    """
    api_key = get_tavily_api_key()
    client = TavilyClient(api_key=api_key)
    results = client.search(query=query, max_results=5)

    raw_results = results.get("results", [])
    if not raw_results:
        return f"No results found for search query: '{query}'."

    formatted_entries = []
    for idx, item in enumerate(raw_results, 1):
        title = item.get("title", "Untitled")
        url = item.get("url", "")
        content = item.get("content", "").strip()
        formatted_entries.append(f"{idx}. [{title}]({url})\n   {content}")

    return "\n\n".join(formatted_entries)


def get_tools() -> List[BaseTool]:
    """Return the list of active tools for agent execution."""
    return [tavily_search]


def create_tool_node(tools: List[BaseTool]) -> ToolNode:
    """Creates and returns a LangGraph ToolNode for executing tools in the graph.

    Args:
        tools: List of LangChain BaseTool instances.

    Returns:
        ToolNode configured with the provided tools.
    """
    return ToolNode(tools=tools)
