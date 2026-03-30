"""Entry point: run the graph locally or serve via FastAPI."""
import asyncio

from langchain_core.messages import HumanMessage

from src.team.graph import graph


async def main():
    result = await graph.ainvoke({
        "messages": [HumanMessage(content="Hello, what can you help me with?")],
        "context": [],
        "next_agent": "",
    })
    for msg in result["messages"]:
        print(f"[{msg.type}] {msg.content}")


if __name__ == "__main__":
    asyncio.run(main())
