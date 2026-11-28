"""Configuration and credential management module.

Handles secure retrieval, validation, and sanitization of environment
variables and user credentials without leaking secrets in logs or exceptions.
"""

import os
from typing import Any, Dict, Optional


class ConfigurationError(ValueError):
    """Raised when application configuration or required credentials are invalid or missing."""

    pass


def sanitize_secret(secret: Optional[str], visible_chars: int = 4) -> str:
    """Mask sensitive string content for safe logging.

    Args:
        secret: The secret string to sanitize.
        visible_chars: Number of trailing characters to keep visible.

    Returns:
        A masked string representation, or '[NOT_SET]' if empty.
    """
    if not secret:
        return "[NOT_SET]"
    clean = str(secret).strip()
    if len(clean) <= visible_chars:
        return "***"
    return f"***{clean[-visible_chars:]}"


def get_groq_api_key(user_inputs: Optional[Dict[str, Any]] = None) -> str:
    """Retrieve and validate the Groq API key from user inputs or environment.

    Args:
        user_inputs: Optional dictionary from UI containing user-submitted controls.

    Returns:
        Valid Groq API key string.

    Raises:
        ConfigurationError: If no valid Groq API key is found.
    """
    key = ""
    if user_inputs and isinstance(user_inputs, dict):
        key = user_inputs.get("GROQ_API_KEY", "") or ""

    if not key or not str(key).strip():
        key = os.environ.get("GROQ_API_KEY", "")

    key = str(key).strip()
    if not key:
        raise ConfigurationError(
            "GROQ_API_KEY is missing. Please provide a valid Groq API key in the UI "
            "or set the GROQ_API_KEY environment variable before initializing the model."
        )
    return key


def get_tavily_api_key(user_inputs: Optional[Dict[str, Any]] = None) -> str:
    """Retrieve and validate the Tavily API key from user inputs or environment.

    Args:
        user_inputs: Optional dictionary from UI containing user-submitted controls.

    Returns:
        Valid Tavily API key string.

    Raises:
        ConfigurationError: If no valid Tavily API key is found.
    """
    key = ""
    if user_inputs and isinstance(user_inputs, dict):
        key = user_inputs.get("TAVILY_API_KEY", "") or ""

    if not key or not str(key).strip():
        key = os.environ.get("TAVILY_API_KEY", "")

    key = str(key).strip()
    if not key:
        raise ConfigurationError(
            "TAVILY_API_KEY is missing. Please provide a valid Tavily API key in the UI "
            "or set the TAVILY_API_KEY environment variable to use web search."
        )
    return key
