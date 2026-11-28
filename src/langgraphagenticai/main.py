"""Main entry point for LangGraph Agentic AI Streamlit application."""

import streamlit as st
from langgraph.checkpoint.memory import MemorySaver

from src.langgraphagenticai.config.settings import ConfigurationError
from src.langgraphagenticai.graph.graph_builder import GraphBuilder
from src.langgraphagenticai.LLMS.groqllm import GroqLLM
from src.langgraphagenticai.ui.streamlitui.display_result import DisplayResultStreamlit
from src.langgraphagenticai.ui.streamlitui.loadui import LoadStreamlitUI


def load_langgraph_agenticai_app() -> None:
    """Loads and runs the LangGraph AgenticAI application with Streamlit UI.

    Initializes state, loads UI controls, maintains checkpointer, and executes
    graph workflows for selected usecases.
    """
    # Initialize checkpointer in session state for cross-rerun persistence
    if "checkpointer" not in st.session_state:
        st.session_state.checkpointer = MemorySaver()

    # Load UI controls from sidebar
    ui = LoadStreamlitUI()
    user_input = ui.load_streamlit_ui()

    if not user_input:
        st.error("Error: Failed to load user controls from the UI.")
        return

    selected_usecase = user_input.get("selected_usecase")
    if not selected_usecase:
        st.error("Error: No usecase selected.")
        return

    # Render previous conversation history for chat usecases
    if selected_usecase in ["Basic Chatbot", "Chatbot With Web"]:
        DisplayResultStreamlit.render_chat_history()

    # Determine user input message
    user_message = ""
    if st.session_state.get("IsFetchButtonClicked"):
        user_message = st.session_state.get("timeframe", "Daily")
        st.session_state.IsFetchButtonClicked = False
    elif selected_usecase in ["Basic Chatbot", "Chatbot With Web"]:
        user_message = st.chat_input("Enter your message:") or ""

    if user_message:
        try:
            # Instantiate LLM with credential validation
            groq_llm = GroqLLM(user_contols_input=user_input)
            model = groq_llm.get_llm_model()

            # Build and compile graph with session checkpointer
            graph_builder = GraphBuilder(model=model, checkpointer=st.session_state.checkpointer)
            graph = graph_builder.setup_graph(selected_usecase)

            # Display and execute result
            display_handler = DisplayResultStreamlit(
                usecase=selected_usecase,
                graph=graph,
                user_message=user_message,
            )
            display_handler.display_result_on_ui()

        except ConfigurationError as ce:
            st.warning(f"Configuration notice: {ce}")
        except Exception as e:
            st.error(f"Application error: {type(e).__name__}: {str(e)}")
