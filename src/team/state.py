from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages


class TeamState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    context: list[str]
    next_agent: str
