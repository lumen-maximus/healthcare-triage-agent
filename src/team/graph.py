from langgraph.graph import StateGraph, START, END

from src.team.state import TeamState
from src.team.agents.supervisor import supervisor_node
from src.team.agents.rag_expert import rag_expert_node
from src.team.agents.researcher import researcher_node


def route_next(state: TeamState) -> str:
    return state.get("next_agent", "end")


builder = StateGraph(TeamState)
builder.add_node("supervisor", supervisor_node)
builder.add_node("rag_expert", rag_expert_node)
builder.add_node("researcher", researcher_node)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges("supervisor", route_next, {
    "rag_expert": "rag_expert",
    "researcher": "researcher",
    "end": END,
})
builder.add_edge("rag_expert", "supervisor")
builder.add_edge("researcher", "supervisor")

graph = builder.compile()
