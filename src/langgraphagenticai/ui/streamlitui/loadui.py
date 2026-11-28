"""Streamlit UI component loader for Agentic Chatbot."""

import os
import uuid

import streamlit as st

from src.langgraphagenticai.ui.uiconfigfile import Config


class LoadStreamlitUI:
    """Renders sidebar controls, inputs, and session configuration."""

    def __init__(self):
        self.config = Config()
        self.user_controls = {}

    def load_streamlit_ui(self):
        page_title = self.config.get_page_title() or "LangGraph Chatbot"
        st.set_page_config(page_title=f"🤖 {page_title}", layout="wide")
        st.header(f"🤖 {page_title}")

        # Initialize session state variables safely
        if "thread_id" not in st.session_state:
            st.session_state.thread_id = str(uuid.uuid4())
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
        if "timeframe" not in st.session_state:
            st.session_state.timeframe = "Daily"
        if "IsFetchButtonClicked" not in st.session_state:
            st.session_state.IsFetchButtonClicked = False

        with st.sidebar:
            # Thread Management & Checkpointing UI
            st.subheader("💬 Conversation Thread")
            short_id = st.session_state.thread_id[:8]
            st.caption(f"Active Thread ID: `{short_id}...`")
            if st.button("➕ New Conversation", use_container_width=True):
                st.session_state.thread_id = str(uuid.uuid4())
                st.session_state.chat_history = []
                st.session_state.IsFetchButtonClicked = False
                st.rerun()

            st.divider()

            # LLM Selection
            llm_options = self.config.get_llm_options()
            self.user_controls["selected_llm"] = st.selectbox("Select LLM", llm_options)

            if self.user_controls["selected_llm"] == "Groq":
                model_options = self.config.get_groq_model_options()
                self.user_controls["selected_groq_model"] = st.selectbox("Select Model", model_options)

                env_groq_key = os.environ.get("GROQ_API_KEY", "")
                self.user_controls["GROQ_API_KEY"] = st.text_input(
                    "Groq API Key",
                    value=env_groq_key,
                    type="password",
                    help="Enter your Groq API key or set the GROQ_API_KEY environment variable.",
                )
                if not self.user_controls["GROQ_API_KEY"]:
                    st.warning("⚠️ Enter your Groq API key to proceed (https://console.groq.com/keys)")

            # Usecase Selection
            usecase_options = self.config.get_usecase_options()
            self.user_controls["selected_usecase"] = st.selectbox("Select Usecase", usecase_options)

            if self.user_controls["selected_usecase"] in ["Chatbot With Web", "AI News"]:
                env_tavily_key = os.environ.get("TAVILY_API_KEY", "")
                self.user_controls["TAVILY_API_KEY"] = st.text_input(
                    "Tavily API Key",
                    value=env_tavily_key,
                    type="password",
                    help="Enter your Tavily API key for real-time web search.",
                )
                if not self.user_controls["TAVILY_API_KEY"]:
                    st.warning("⚠️ Enter your Tavily API key to proceed (https://app.tavily.com)")

            if self.user_controls["selected_usecase"] == "AI News":
                st.subheader("📰 AI News Explorer")
                time_frame = st.selectbox(
                    "📅 Select Time Frame",
                    ["Daily", "Weekly", "Monthly"],
                    index=0,
                )
                if st.button("🔍 Fetch Latest AI News", use_container_width=True):
                    st.session_state.IsFetchButtonClicked = True
                    st.session_state.timeframe = time_frame

        return self.user_controls
