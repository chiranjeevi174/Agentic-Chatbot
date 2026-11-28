"""Tests for conversation history tracking across interactions."""

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import HumanMessage

from src.langgraphagenticai.graph.graph_builder import GraphBuilder


def test_conversation_history_accumulation(checkpointer):
    """Verify that multiple turns in the same thread preserve conversational history."""
    model = FakeListChatModel(
        responses=[
            "Response to turn 1",
            "Response to turn 2",
        ]
    )

    builder = GraphBuilder(model=model, checkpointer=checkpointer)
    graph = builder.setup_graph("Basic Chatbot")

    config = {"configurable": {"thread_id": "test_thread_history"}}

    # Turn 1
    state_turn1 = graph.invoke(
        {"messages": [HumanMessage(content="User turn 1")]},
        config=config,
    )
    assert len(state_turn1["messages"]) == 2
    assert state_turn1["messages"][0].content == "User turn 1"
    assert state_turn1["messages"][1].content == "Response to turn 1"

    # Turn 2
    state_turn2 = graph.invoke(
        {"messages": [HumanMessage(content="User turn 2")]},
        config=config,
    )
    assert len(state_turn2["messages"]) == 4
    assert state_turn2["messages"][0].content == "User turn 1"
    assert state_turn2["messages"][1].content == "Response to turn 1"
    assert state_turn2["messages"][2].content == "User turn 2"
    assert state_turn2["messages"][3].content == "Response to turn 2"
