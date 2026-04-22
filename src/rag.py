import os
from pathlib import Path
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

KB_DIR = Path(__file__).parent / "knowledge_base"
CHROMA_DIR = Path(__file__).parent.parent / "chroma_db"


def get_embeddings():
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


def load_knowledge_base() -> Chroma:
    docs = []
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

    for md_file in KB_DIR.glob("*.md"):
        loader = TextLoader(str(md_file), encoding="utf-8")
        raw = loader.load()
        docs.extend(splitter.split_documents(raw))

    vectorstore = Chroma.from_documents(docs, get_embeddings(), persist_directory=str(CHROMA_DIR))
    return vectorstore


def get_retriever():
    if CHROMA_DIR.exists():
        vectorstore = Chroma(persist_directory=str(CHROMA_DIR), embedding_function=get_embeddings())
    else:
        vectorstore = load_knowledge_base()
    return vectorstore.as_retriever(search_kwargs={"k": 3})


def retrieve_context(query: str) -> str:
    retriever = get_retriever()
    docs = retriever.invoke(query)
    return "\n\n".join(doc.page_content for doc in docs)
