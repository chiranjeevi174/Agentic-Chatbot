"""Tests for LangGraph checkpoint isolation across threads."""

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import HumanMessage

from src.langgraphagenticai.graph.graph_builder import GraphBuilder


def test_thread_checkpoint_isolation(checkpointer):
    """Verify that separate threads maintain completely isolated state and do not leak messages."""
    model = FakeListChatModel(
        responses=[
            "Answer for Thread Alpha",
            "Answer for Thread Beta",
        ]
    )

    builder = GraphBuilder(model=model, checkpointer=checkpointer)
    graph = builder.setup_graph("Basic Chatbot")

    config_alpha = {"configurable": {"thread_id": "thread_alpha"}}
    config_beta = {"configurable": {"thread_id": "thread_beta"}}

    # Invoke Thread Alpha
    state_alpha = graph.invoke(
        {"messages": [HumanMessage(content="Hello from Thread Alpha")]},
        config=config_alpha,
    )
    assert len(state_alpha["messages"]) == 2
    assert state_alpha["messages"][0].content == "Hello from Thread Alpha"
    assert state_alpha["messages"][1].content == "Answer for Thread Alpha"

    # Invoke Thread Beta
    state_beta = graph.invoke(
        {"messages": [HumanMessage(content="Hello from Thread Beta")]},
        config=config_beta,
    )
    assert len(state_beta["messages"]) == 2
    assert state_beta["messages"][0].content == "Hello from Thread Beta"
    assert state_beta["messages"][1].content == "Answer for Thread Beta"

    # Verify Thread Beta contains no messages from Thread Alpha
    beta_contents = [m.content for m in state_beta["messages"]]
    assert "Hello from Thread Alpha" not in beta_contents
    assert "Answer for Thread Alpha" not in beta_contents

    # Verify Thread Alpha snapshot remains intact and unpolluted
    alpha_contents = [m.content for m in state_alpha["messages"]]
    assert "Hello from Thread Beta" not in alpha_contents
