import os

from langchain_ollama import ChatOllama

_model = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b")
_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

llm = ChatOllama(model=_model, base_url=_base_url, temperature=0)
