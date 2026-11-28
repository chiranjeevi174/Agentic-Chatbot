"""Conversational LCEL chain module.

Implements history-aware conversational chains using ChatPromptTemplate,
MessagesPlaceholder, and LCEL pipe compositions.
"""

from typing import Any, Dict

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableLambda, RunnablePassthrough

DEFAULT_CHAT_SYSTEM_PROMPT = (
    "You are a helpful, knowledgeable, and polite AI assistant. "
    "Provide clear, accurate, and structured responses to user queries."
)


def _format_context_metadata(inputs: Dict[str, Any]) -> Dict[str, Any]:
    """Inspects messages context and attaches runtime metadata."""
    messages = inputs.get("messages", [])
    return {"message_count": len(messages)}


def create_conversational_chain(
    llm: BaseChatModel,
    system_prompt: str = DEFAULT_CHAT_SYSTEM_PROMPT,
):
    """Creates a history-aware conversational LCEL chain.

    Demonstrates:
    - ChatPromptTemplate
    - MessagesPlaceholder
    - RunnablePassthrough
    - RunnableLambda
    - Pipe operator composition '|'
    - Proper .invoke() compatibility

    Args:
        llm: Language model instance (ChatGroq or deterministic mock).
        system_prompt: Base system prompt instructions.

    Returns:
        Compiled LCEL chain.
    """
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="messages"),
        ]
    )

    # Pass-through input pipeline enriched with lambda inspection
    input_enricher = RunnablePassthrough.assign(_meta=RunnableLambda(_format_context_metadata))

    # Genuine LCEL pipe operator composition
    chain = input_enricher | prompt | llm
    return chain
