from langchain_core.messages import AIMessage

from src.team.llm import llm
from src.team.state import TeamState


async def researcher_node(state: TeamState) -> dict:
    query = state["messages"][-1].content
    prompt = f"Research and provide a comprehensive answer to: {query}"
    response = await llm.ainvoke(prompt)
    return {
        "messages": [AIMessage(content=response.content)],
        "next_agent": "end",
    }
