"""Basic chatbot node implementation using LCEL chain."""

from typing import Any, Dict

from src.langgraphagenticai.chains.chat_chain import create_conversational_chain
from src.langgraphagenticai.state.state import State


class BasicChatbotNode:
    """Basic Chatbot node powered by a history-aware LCEL chain."""

    def __init__(self, model):
        self.llm = model
        self.chain = create_conversational_chain(model)

    def process(self, state: State) -> Dict[str, Any]:
        """Processes the input state and generates a chatbot response.

        Args:
            state: Graph state containing message history.

        Returns:
            Dictionary with updated messages containing the assistant response.
        """
        messages = state.get("messages", [])
        response = self.chain.invoke({"messages": messages})
        return {"messages": [response]}
