"""Graph builder for LangGraph workflows.

Supports Basic Chatbot, Tool-enabled Agent with web search, and AI News Explorer.
Integrates LangGraph checkpointing with thread isolation and conditional tool routing.
"""

from typing import Any, Optional

from langgraph.graph import END, START, StateGraph

from src.langgraphagenticai.nodes.ai_news_node import AINewsNode
from src.langgraphagenticai.nodes.basic_chatbot_node import BasicChatbotNode
from src.langgraphagenticai.nodes.chatbot_with_Tool_node import ChatbotWithToolNode
from src.langgraphagenticai.state.state import State
from src.langgraphagenticai.tools.search_tool import create_tool_node, get_tools


def route_tools(state: State) -> str:
    """Conditional routing function determining whether to call tools or finish.

    Inspects the last message in state. If tool_calls are present, routes to
    the 'tools' node; otherwise routes to END.

    Args:
        state: Current graph state.

    Returns:
        Node name 'tools' or 'END'.
    """
    messages = state.get("messages", [])
    if not messages:
        return END

    last_message = messages[-1]
    if hasattr(last_message, "tool_calls") and bool(last_message.tool_calls):
        return "tools"
    return END


class GraphBuilder:
    """Builds and compiles stateful LangGraph graphs with optional checkpointing."""

    def __init__(self, model: Any, checkpointer: Optional[Any] = None):
        self.llm = model
        self.checkpointer = checkpointer
        self.graph_builder = StateGraph(State)

    def basic_chatbot_build_graph(self) -> None:
        """Builds a basic conversational chatbot graph."""
        basic_chatbot_node = BasicChatbotNode(self.llm)
        self.graph_builder.add_node("chatbot", basic_chatbot_node.process)
        self.graph_builder.add_edge(START, "chatbot")
        self.graph_builder.add_edge("chatbot", END)

    def chatbot_with_tools_build_graph(self) -> None:
        """Builds a tool-calling conversational agent graph with conditional routing.

        Flow:
        START -> chatbot -> (conditional: tool_calls? -> tools, else -> END)
        tools -> chatbot -> (model synthesizes final answer) -> END
        """
        tools = get_tools()
        tool_node = create_tool_node(tools)

        chatbot_node_obj = ChatbotWithToolNode(self.llm)
        chatbot_node_fn = chatbot_node_obj.create_chatbot(tools)

        self.graph_builder.add_node("chatbot", chatbot_node_fn)
        self.graph_builder.add_node("tools", tool_node)

        self.graph_builder.add_edge(START, "chatbot")
        self.graph_builder.add_conditional_edges(
            "chatbot",
            route_tools,
            {"tools": "tools", END: END},
        )
        self.graph_builder.add_edge("tools", "chatbot")

    def ai_news_builder_graph(self) -> None:
        """Builds a sequential news fetching, summarization, and file-saving graph."""
        ai_news_node = AINewsNode(self.llm)

        self.graph_builder.add_node("fetch_news", ai_news_node.fetch_news)
        self.graph_builder.add_node("summarize_news", ai_news_node.summarize_news)
        self.graph_builder.add_node("save_result", ai_news_node.save_result)

        self.graph_builder.set_entry_point("fetch_news")
        self.graph_builder.add_edge("fetch_news", "summarize_news")
        self.graph_builder.add_edge("summarize_news", "save_result")
        self.graph_builder.add_edge("save_result", END)

    def setup_graph(self, usecase: str, checkpointer: Optional[Any] = None) -> Any:
        """Configures and compiles the graph for the requested usecase.

        Args:
            usecase: Name of selected use case ("Basic Chatbot", "Chatbot With Web", "AI News").
            checkpointer: Optional LangGraph checkpoint saver (defaults to self.checkpointer).

        Returns:
            Compiled LangGraph graph ready for invocation or streaming.
        """
        if usecase == "Basic Chatbot":
            self.basic_chatbot_build_graph()
        elif usecase == "Chatbot With Web":
            self.chatbot_with_tools_build_graph()
        elif usecase == "AI News":
            self.ai_news_builder_graph()
        else:
            raise ValueError(f"Unsupported usecase: '{usecase}'")

        active_checkpointer = checkpointer if checkpointer is not None else self.checkpointer
        return self.graph_builder.compile(checkpointer=active_checkpointer)
