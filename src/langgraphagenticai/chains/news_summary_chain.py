"""News summarization LCEL pipeline module.

Demonstrates LCEL composition using RunnableParallel, RunnablePassthrough,
RunnableLambda, ChatPromptTemplate, and StrOutputParser.
"""

from datetime import datetime, timezone
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough


def get_processing_timestamp(_: Any = None) -> str:
    """Returns current UTC timestamp in ISO-like format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def extract_articles_text(input_data: Any) -> str:
    """Normalizes input articles into a formatted text block."""
    if isinstance(input_data, str):
        return input_data
    if isinstance(input_data, dict):
        return str(input_data.get("articles", ""))
    return str(input_data)


def extract_frequency(input_data: Any) -> str:
    """Extracts summary frequency timeframe from input."""
    if isinstance(input_data, dict):
        return str(input_data.get("frequency", "daily"))
    return "daily"


def create_news_summary_chain(llm: BaseChatModel):
    """Builds a structured news summarization LCEL pipeline.

    Demonstrates:
    - RunnableParallel
    - RunnablePassthrough
    - RunnableLambda
    - ChatPromptTemplate
    - BaseChatModel (ChatGroq or mock)
    - StrOutputParser
    - Pipe operator '|' composition

    Args:
        llm: Language model instance.

    Returns:
        Compiled LCEL chain with StrOutputParser.
    """
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are an expert technology news analyst. Summarize the provided AI news articles "
                "into a clean, structured Markdown report. For each news item, include:\n"
                "- Date and source URL as markdown link\n"
                "- A concise, high-impact summary of key developments\n"
                "- Technical significance and industry impact\n\n"
                "Report frequency scope: {frequency}\n"
                "Generation timestamp: {timestamp}\n"
                "Format neatly with headers and bullet points.",
            ),
            ("user", "Articles to summarize:\n\n{articles}"),
        ]
    )

    # Input preparation using RunnableParallel, RunnablePassthrough, and RunnableLambda
    input_preparation = RunnableParallel(
        {
            "articles": RunnablePassthrough() | RunnableLambda(extract_articles_text),
            "frequency": RunnableLambda(extract_frequency),
            "timestamp": RunnableLambda(get_processing_timestamp),
        }
    )

    # Pipe operator composition to StrOutputParser
    chain = input_preparation | prompt | llm | StrOutputParser()
    return chain
