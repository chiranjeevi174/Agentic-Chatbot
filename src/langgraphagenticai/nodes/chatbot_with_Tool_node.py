"""Tool-enabled chatbot node for LangGraph agents.

Binds active tools to the chat model and creates a history-aware agent node.
"""

from typing import Any, Callable, Dict, List

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import BaseTool

from src.langgraphagenticai.state.state import State

AGENT_SYSTEM_PROMPT = (
    "You are an intelligent and helpful AI assistant equipped with real-time web search capabilities. "
    "When a user asks about current events, live information, recent developments, or questions requiring "
    "external verification, use the tavily_search tool to find accurate and up-to-date data. "
    "When sufficient information is available or the query is general, respond directly, clearly, and concisely. "
    "Always cite relevant sources with markdown links when tool results are used."
)


class ChatbotWithToolNode:
    """Chatbot node enhanced with tool-binding and LCEL history-aware prompts."""

    def __init__(self, model: Any):
        self.llm = model
        self.bound_chain = None

    def create_chatbot(self, tools: List[BaseTool]) -> Callable[..., Any]:
        """Binds tools to the language model and returns a state-processing node function.

        Args:
            tools: List of LangChain tools to bind to the model.

        Returns:
            A callable node function compatible with LangGraph.
        """
        llm_with_tools = self.llm.bind_tools(tools)
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", AGENT_SYSTEM_PROMPT),
                MessagesPlaceholder(variable_name="messages"),
            ]
        )
        chain = prompt | llm_with_tools
        self.bound_chain = chain

        def chatbot_node(state: State) -> Dict[str, Any]:
            messages = state.get("messages", [])
            response = chain.invoke({"messages": messages})
            return {"messages": [response]}

        return chatbot_node

    def process(self, state: State) -> Dict[str, Any]:
        """Directly processes the state using the bound chain if available, or direct model."""
        messages = state.get("messages", [])
        if self.bound_chain:
            response = self.bound_chain.invoke({"messages": messages})
        else:
            response = self.llm.invoke(messages)
        return {"messages": [response]}
