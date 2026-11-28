"""Graph state definitions for LangGraph workflows."""

from typing import Annotated, Any, List, Optional

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class State(TypedDict, total=False):
    """Represents the graph execution state.

    Attributes:
        messages: Append-only message history handled by LangGraph's add_messages reducer.
        news_data: Optional list of fetched news items.
        summary: Optional generated summary content.
        frequency: News reporting frequency scope (daily/weekly/monthly).
        filename: Destination path of persisted report file.
    """

    messages: Annotated[List[Any], add_messages]
    news_data: Optional[List[Any]]
    summary: Optional[str]
    frequency: Optional[str]
    filename: Optional[str]
