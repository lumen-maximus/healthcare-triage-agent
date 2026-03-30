from langchain_core.messages import AIMessage

from src.team.llm import llm
from src.team.state import TeamState

SYSTEM = """You are a supervisor routing tasks to specialists.
Available agents: rag_expert, researcher.
Respond with ONLY the agent name, or 'end' if the task is complete."""


async def supervisor_node(state: TeamState) -> dict:
    messages = [{"role": "system", "content": SYSTEM}, *state["messages"]]
    response = await llm.ainvoke(messages)
    content = response.content if isinstance(response.content, str) else str(response.content)
    next_agent = content.strip().lower()
    if next_agent not in ("rag_expert", "researcher"):
        next_agent = "end"
    return {
        "messages": [AIMessage(content=f"Routing to: {next_agent}")],
        "next_agent": next_agent,
    }
