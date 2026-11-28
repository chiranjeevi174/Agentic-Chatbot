"""AI News explorer node implementation using LCEL summarization pipeline."""

import os
from typing import Any, Dict, List, Literal

from tavily import TavilyClient

from src.langgraphagenticai.chains.news_summary_chain import create_news_summary_chain
from src.langgraphagenticai.config.settings import get_tavily_api_key
from src.langgraphagenticai.state.state import State


class AINewsNode:
    """Fetches, summarizes, and persists AI news using genuine LCEL pipelines."""

    def __init__(self, llm: Any):
        self.llm = llm
        self.summary_chain = create_news_summary_chain(llm)
        self.state: Dict[str, Any] = {}

    def fetch_news(self, state: State) -> Dict[str, Any]:
        """Fetches AI news via Tavily based on requested frequency.

        Args:
            state: Graph state containing frequency message.

        Returns:
            Updated state with 'news_data' and 'frequency'.
        """
        messages: List[Any] = state.get("messages", [])
        frequency = "daily"
        if messages:
            first_msg = messages[0]
            if hasattr(first_msg, "content"):
                frequency = str(first_msg.content).lower().strip()
            elif isinstance(first_msg, tuple) and len(first_msg) > 1:
                frequency = str(first_msg[1]).lower().strip()
            else:
                frequency = str(first_msg).lower().strip()

        if frequency not in ["daily", "weekly", "monthly", "year"]:
            frequency = "daily"

        self.state["frequency"] = frequency

        time_range_map: Dict[str, Literal["day", "week", "month", "year"]] = {
            "daily": "day",
            "weekly": "week",
            "monthly": "month",
            "year": "year",
        }
        days_map = {"daily": 1, "weekly": 7, "monthly": 30, "year": 366}

        api_key = get_tavily_api_key()
        client = TavilyClient(api_key=api_key)

        response = client.search(
            query="Top Artificial Intelligence (AI) technology news India and globally",
            topic="news",
            time_range=time_range_map.get(frequency, "day"),
            include_answer="advanced",
            max_results=10,
            days=days_map.get(frequency, 1),
        )

        results = response.get("results", [])
        self.state["news_data"] = results
        return {"news_data": results, "frequency": frequency}

    def summarize_news(self, state: State) -> Dict[str, Any]:
        """Summarizes fetched news using the genuine LCEL pipeline.

        Args:
            state: Graph state containing 'news_data'.

        Returns:
            Updated state with 'summary'.
        """
        news_items = state.get("news_data") or self.state.get("news_data", [])
        frequency = state.get("frequency") or self.state.get("frequency", "daily")

        articles_str = "\n\n".join(
            [
                f"Title: {item.get('title', 'No Title')}\n"
                f"Content: {item.get('content', '')}\n"
                f"URL: {item.get('url', '')}\n"
                f"Date: {item.get('published_date', '')}"
                for item in news_items
            ]
        )

        if not articles_str.strip():
            articles_str = "No recent articles retrieved for this timeframe."

        summary = self.summary_chain.invoke(
            {
                "articles": articles_str,
                "frequency": frequency,
            }
        )

        self.state["summary"] = summary
        return {"summary": summary}

    def save_result(self, state: State) -> Dict[str, Any]:
        """Persists generated summary to markdown file in AINews directory."""
        frequency = state.get("frequency") or self.state.get("frequency", "daily")
        summary = state.get("summary") or self.state.get("summary", "")

        filename = f"./AINews/{frequency.lower()}_summary.md"
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"# {frequency.capitalize()} AI News Summary\n\n")
            f.write(summary)

        self.state["filename"] = filename
        return {"filename": filename}
