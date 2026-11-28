"""Observability and LangSmith configuration module."""

import logging
import os
from typing import Any, Dict, List, Optional

from langchain_core.callbacks import BaseCallbackHandler

from src.langgraphagenticai.callbacks.logging_callback import AgentLoggingCallbackHandler
from src.langgraphagenticai.config.settings import sanitize_secret

logger = logging.getLogger("agentic_chatbot.observability")


def configure_observability(
    project_name: str = "Agentic-Chatbot-LangGraph",
    enable_custom_handler: bool = True,
    verbose: bool = False,
) -> Dict[str, Any]:
    """Inspects and configures observability and tracing options.

    Safely configures LangSmith tracing if credentials are present without
    exposing secret values.

    Args:
        project_name: Optional LangSmith project name.
        enable_custom_handler: Whether to create an AgentLoggingCallbackHandler.
        verbose: Verbosity flag for logging.

    Returns:
        Dictionary with observability status and callback list.
    """
    callbacks: List[BaseCallbackHandler] = []
    custom_handler: Optional[AgentLoggingCallbackHandler] = None

    if enable_custom_handler:
        custom_handler = AgentLoggingCallbackHandler(verbose=verbose)
        callbacks.append(custom_handler)

    langsmith_tracing = os.environ.get("LANGCHAIN_TRACING_V2", "").lower() in ["true", "1"]
    langsmith_api_key = os.environ.get("LANGCHAIN_API_KEY", "")

    if langsmith_tracing:
        if langsmith_api_key:
            os.environ.setdefault("LANGCHAIN_PROJECT", project_name)
            masked_key = sanitize_secret(langsmith_api_key)
            logger.info("LangSmith tracing enabled for project '%s' (Key: %s)", project_name, masked_key)
        else:
            logger.warning("LANGCHAIN_TRACING_V2 is set to true, but LANGCHAIN_API_KEY is missing.")

    return {
        "langsmith_tracing": bool(langsmith_tracing and langsmith_api_key),
        "project_name": os.environ.get("LANGCHAIN_PROJECT", project_name),
        "callbacks": callbacks,
        "custom_handler": custom_handler,
    }
