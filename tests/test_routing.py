"""Tests for conditional tool routing in LangGraph agent."""

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import END

from src.langgraphagenticai.graph.graph_builder import route_tools
from src.langgraphagenticai.state.state import State


def test_route_tools_with_tool_calls():
    """Verify route_tools routes to 'tools' when the last message has tool_calls."""
    message_with_call = AIMessage(
        content="",
        tool_calls=[
            {
                "name": "tavily_search",
                "args": {"query": "pytest"},
                "id": "call_123",
            }
        ],
    )
    state: State = {"messages": [HumanMessage(content="Search for pytest"), message_with_call]}

    destination = route_tools(state)
    assert destination == "tools"


def test_route_tools_without_tool_calls():
    """Verify route_tools routes to END when the last message has no tool_calls."""
    direct_answer = AIMessage(content="Here is a direct response.", tool_calls=[])
    state: State = {"messages": [HumanMessage(content="Hello"), direct_answer]}

    destination = route_tools(state)
    assert destination == END


def test_route_tools_empty_messages():
    """Verify route_tools routes to END when message history is empty."""
    state: State = {"messages": []}
    destination = route_tools(state)
    assert destination == END
