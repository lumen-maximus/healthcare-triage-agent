from src.team.database import retriever


async def rag_search(query: str) -> list[str]:
    docs = await retriever.ainvoke(query)
    return [doc.page_content for doc in docs]
