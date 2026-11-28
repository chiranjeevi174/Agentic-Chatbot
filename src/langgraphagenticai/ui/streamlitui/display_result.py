"""Streamlit UI result rendering and interaction handler for LangGraph outputs."""

import os
from typing import Any, Dict

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage


class DisplayResultStreamlit:
    """Renders user and assistant interactions, tool invocations, and news summaries."""

    def __init__(self, usecase: str, graph: Any, user_message: str):
        self.usecase = usecase
        self.graph = graph
        self.user_message = user_message

    @staticmethod
    def render_chat_history() -> None:
        """Renders previously stored messages from session state across reruns."""
        for msg in st.session_state.get("chat_history", []):
            role = msg.get("role", "assistant")
            content = msg.get("content", "")
            with st.chat_message(role):
                st.markdown(content)

    def display_result_on_ui(self) -> None:
        """Executes the graph and displays the results on the Streamlit UI."""
        usecase = self.usecase
        graph = self.graph
        user_message = self.user_message

        thread_id = st.session_state.get("thread_id", "default_thread")
        run_config: Dict[str, Any] = {"configurable": {"thread_id": thread_id}}

        if usecase == "Basic Chatbot":
            with st.chat_message("user"):
                st.markdown(user_message)
            st.session_state.chat_history.append({"role": "user", "content": user_message})

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    initial_state = {"messages": [HumanMessage(content=user_message)]}
                    result = graph.invoke(initial_state, config=run_config)
                    last_msg = result["messages"][-1]
                    response_text = getattr(last_msg, "content", str(last_msg))
                    st.markdown(response_text)

            st.session_state.chat_history.append({"role": "assistant", "content": response_text})

        elif usecase == "Chatbot With Web":
            with st.chat_message("user"):
                st.markdown(user_message)
            st.session_state.chat_history.append({"role": "user", "content": user_message})

            with st.chat_message("assistant"):
                with st.spinner("Investigating with real-time web search..."):
                    initial_state = {"messages": [HumanMessage(content=user_message)]}
                    result = graph.invoke(initial_state, config=run_config)

                    tool_messages = [m for m in result.get("messages", []) if isinstance(m, ToolMessage)]
                    if tool_messages:
                        for tool_msg in tool_messages:
                            with st.expander(
                                f"🔍 Web Search Results: `{tool_msg.name or 'tavily_search'}`", expanded=False
                            ):
                                st.markdown(tool_msg.content)

                    # Find final assistant response
                    ai_messages = [
                        m
                        for m in result.get("messages", [])
                        if isinstance(m, AIMessage) and bool(m.content) and not getattr(m, "tool_calls", None)
                    ]
                    if not ai_messages:
                        ai_messages = [
                            m
                            for m in result.get("messages", [])
                            if isinstance(m, AIMessage) and bool(m.content)
                        ]

                    if ai_messages:
                        final_msg = ai_messages[-1]
                        final_text = final_msg.content
                    else:
                        final_text = "I processed your request, but no additional response was generated."

                    st.markdown(final_text)

            st.session_state.chat_history.append({"role": "assistant", "content": final_text})

        elif usecase == "AI News":
            frequency = self.user_message.strip()
            with st.spinner(f"Fetching and summarizing {frequency} AI news... ⏳"):
                try:
                    graph.invoke({"messages": [HumanMessage(content=frequency)]})
                    report_path = f"./AINews/{frequency.lower()}_summary.md"

                    if os.path.exists(report_path):
                        with open(report_path, "r", encoding="utf-8") as f:
                            markdown_content = f.read()
                        st.markdown(markdown_content, unsafe_allow_html=True)
                    else:
                        st.error(f"Report file not found at expected location: {report_path}")
                except Exception as e:
                    st.error(f"Failed to generate AI news summary: {e}")
