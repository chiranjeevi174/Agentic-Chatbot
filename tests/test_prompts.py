"""Tests for LangChain prompt templates and MessagesPlaceholder construction."""

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from src.langgraphagenticai.chains.chat_chain import DEFAULT_CHAT_SYSTEM_PROMPT


def test_chat_prompt_template_with_messages_placeholder():
    """Verify ChatPromptTemplate formats system prompt and dynamic messages list."""
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", DEFAULT_CHAT_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="messages"),
        ]
    )

    history = [
        HumanMessage(content="Hello AI"),
        AIMessage(content="Hello user, how can I assist you?"),
        HumanMessage(content="Explain LangGraph."),
    ]

    formatted_value = prompt.format_prompt(messages=history)
    messages = formatted_value.to_messages()

    assert len(messages) == 4
    assert isinstance(messages[0], SystemMessage)
    assert messages[0].content == DEFAULT_CHAT_SYSTEM_PROMPT
    assert isinstance(messages[1], HumanMessage)
    assert messages[1].content == "Hello AI"
    assert isinstance(messages[2], AIMessage)
    assert messages[2].content == "Hello user, how can I assist you?"
    assert isinstance(messages[3], HumanMessage)
    assert messages[3].content == "Explain LangGraph."


def test_chat_prompt_empty_messages_placeholder():
    """Verify MessagesPlaceholder functions cleanly when history is empty."""
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "System instruction"),
            MessagesPlaceholder(variable_name="messages"),
        ]
    )

    formatted = prompt.format_prompt(messages=[])
    messages = formatted.to_messages()

    assert len(messages) == 1
    assert messages[0].content == "System instruction"


def test_chat_prompt_variable_validation():
    """Verify input variables include the MessagesPlaceholder name."""
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "Test system prompt"),
            MessagesPlaceholder(variable_name="chat_history"),
        ]
    )

    assert "chat_history" in prompt.input_variables
