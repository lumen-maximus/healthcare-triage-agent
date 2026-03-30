import os

from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma

_embed_model = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

embeddings = OllamaEmbeddings(model=_embed_model, base_url=_base_url)

vectorstore = Chroma(
    collection_name="documents",
    embedding_function=embeddings,
    persist_directory="vectorstore",
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
