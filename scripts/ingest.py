"""Ingest documents from data/ into the vector store."""
import glob

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.team.database import vectorstore


def ingest():
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    files = glob.glob("data/**/*.*", recursive=True)
    for path in files:
        try:
            docs = TextLoader(path).load()
            chunks = splitter.split_documents(docs)
            vectorstore.add_documents(chunks)
            print(f"  indexed {path} ({len(chunks)} chunks)")
        except Exception as e:
            print(f"  skip {path}: {e}")
    print(f"Done. {len(files)} files processed.")


if __name__ == "__main__":
    ingest()
