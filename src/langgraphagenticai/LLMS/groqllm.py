from typing import Any, Dict, List, Optional

from langchain_core.callbacks import BaseCallbackHandler
from langchain_groq import ChatGroq
from pydantic import SecretStr

from src.langgraphagenticai.config.settings import ConfigurationError, get_groq_api_key


class GroqLLM:
    """Manages Groq chat model instantiation and configuration."""

    def __init__(self, user_contols_input: Optional[Dict[str, Any]] = None):
        self.user_controls_input = user_contols_input or {}

    def get_api_key(self) -> str:
        """Securely retrieves and validates the Groq API key."""
        return get_groq_api_key(self.user_controls_input)

    def get_llm_model(
        self,
        callbacks: Optional[List[BaseCallbackHandler]] = None,
        temperature: float = 0.7,
        streaming: bool = True,
    ) -> ChatGroq:
        """Initializes and returns a ChatGroq instance with validated credentials.

        Args:
            callbacks: Optional list of callback handlers.
            temperature: Sampling temperature for generation.
            streaming: Whether to enable streaming responses.

        Returns:
            Configured ChatGroq model instance.

        Raises:
            ConfigurationError: When Groq credentials are missing or empty.
            RuntimeError: When model instantiation fails.
        """
        api_key = self.get_api_key()
        selected_groq_model = self.user_controls_input.get("selected_groq_model") or "llama-3.3-70b-versatile"
        selected_groq_model = str(selected_groq_model).strip()

        try:
            return ChatGroq(
                api_key=SecretStr(api_key),
                model=selected_groq_model,
                temperature=temperature,
                streaming=streaming,
                callbacks=callbacks,
            )
        except ConfigurationError:
            raise
        except Exception as e:
            raise RuntimeError(
                f"Failed to initialize ChatGroq model '{selected_groq_model}': {type(e).__name__}: {str(e)}"
            ) from e
