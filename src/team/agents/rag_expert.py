from langchain_core.messages import AIMessage

from src.team.llm import llm
from src.team.state import TeamState
from src.team.tools.rag_tool import rag_search


async def rag_expert_node(state: TeamState) -> dict:
    content = state["messages"][-1].content
    query = content if isinstance(content, str) else str(content)
    docs = await rag_search(query)
    context = "\n\n".join(docs)
    prompt = f"Answer based on this context:\n\n{context}\n\nQuestion: {query}"
    response = await llm.ainvoke(prompt)
    return {
        "messages": [AIMessage(content=response.content)],
        "context": docs,
        "next_agent": "end",
    }
