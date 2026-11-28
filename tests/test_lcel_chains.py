"""Tests for LangChain LCEL composition and execution."""

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import AIMessage, HumanMessage

from src.langgraphagenticai.chains.chat_chain import create_conversational_chain
from src.langgraphagenticai.chains.news_summary_chain import create_news_summary_chain


def test_conversational_chain_lcel_execution(fake_llm):
    """Verify conversational chain composed with pipe operator executes via invoke."""
    chain = create_conversational_chain(fake_llm)

    input_data = {
        "messages": [
            HumanMessage(content="What is LangChain?"),
        ]
    }

    result = chain.invoke(input_data)
    assert isinstance(result, AIMessage)
    assert result.content == "This is a deterministic assistant answer."


def test_news_summary_chain_lcel_composition():
    """Verify news summary chain executes RunnableParallel -> Prompt -> Model -> StrOutputParser."""
    fake_model = FakeListChatModel(responses=["# Summary\n- High impact breakthrough in AI."])
    chain = create_news_summary_chain(fake_model)

    raw_articles = "Title: New LLM\nContent: Major model release\nURL: https://example.com"
    result = chain.invoke(
        {
            "articles": raw_articles,
            "frequency": "weekly",
        }
    )

    # StrOutputParser should output plain string, not AIMessage
    assert isinstance(result, str)
    assert "# Summary" in result
    assert "High impact breakthrough in AI." in result


def test_news_summary_chain_with_string_input():
    """Verify news summary chain accepts raw string input via RunnablePassthrough/Lambda."""
    fake_model = FakeListChatModel(responses=["Summarized content string"])
    chain = create_news_summary_chain(fake_model)

    result = chain.invoke("Direct article text input")
    assert isinstance(result, str)
    assert result == "Summarized content string"
