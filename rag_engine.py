"""
rag_engine.py
RAG (Retrieval-Augmented Generation) system.
Loads mental health knowledge documents, embeds them with
sentence-transformers (free, runs locally — no API needed),
stores in ChromaDB, and retrieves relevant context at query time.
"""

import os
from pathlib import Path
from typing import Optional

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_chroma import Chroma

DOCS_DIR = Path("rag_docs")
CHROMA_DIR = "chroma_db"
EMBED_MODEL = "all-MiniLM-L6-v2"   # Fast, free, runs locally
CHUNK_SIZE = 600
CHUNK_OVERLAP = 80
TOP_K = 3   # Number of relevant chunks to retrieve

_vectorstore: Optional[Chroma] = None


def _get_embeddings():
    return SentenceTransformerEmbeddings(model_name=EMBED_MODEL)


def build_vectorstore(force_rebuild: bool = False) -> Chroma:
    """
    Build or load the ChromaDB vector store.
    If chroma_db/ already exists and force_rebuild=False, loads from disk.
    """
    global _vectorstore

    embeddings = _get_embeddings()

    if not force_rebuild and Path(CHROMA_DIR).exists():
        print("[RAG] Loading existing vector store from disk...")
        _vectorstore = Chroma(
            persist_directory=CHROMA_DIR,
            embedding_function=embeddings
        )
        count = _vectorstore._collection.count()
        print(f"[RAG] Loaded {count} chunks from vector store.")
        return _vectorstore

    print("[RAG] Building vector store from documents...")

    if not DOCS_DIR.exists() or not list(DOCS_DIR.glob("*.txt")):
        raise FileNotFoundError(
            f"RAG docs directory '{DOCS_DIR}' is empty or missing. "
            "Add .txt files to rag_docs/ before starting."
        )

    # Load documents
    loader = DirectoryLoader(
        str(DOCS_DIR),
        glob="*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
        show_progress=True
    )
    docs = loader.load()
    print(f"[RAG] Loaded {len(docs)} documents.")

    # Split into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    chunks = splitter.split_documents(docs)
    print(f"[RAG] Split into {len(chunks)} chunks.")

    # Embed and store
    _vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DIR
    )
    print(f"[RAG] Vector store built and saved to '{CHROMA_DIR}'.")
    return _vectorstore


def get_vectorstore() -> Chroma:
    global _vectorstore
    if _vectorstore is None:
        _vectorstore = build_vectorstore()
    return _vectorstore


def retrieve_context(query: str, k: int = TOP_K) -> str:
    """
    Retrieve the most relevant knowledge chunks for a given user query.
    Returns a formatted string ready to inject into the prompt.
    """
    try:
        vs = get_vectorstore()
        results = vs.similarity_search_with_score(query, k=k)

        if not results:
            return ""

        # Filter by relevance score (lower = more similar in Chroma's L2 distance)
        relevant = [(doc, score) for doc, score in results if score < 1.5]
        if not relevant:
            return ""

        context_parts = []
        for doc, score in relevant:
            source = Path(doc.metadata.get("source", "knowledge base")).stem
            context_parts.append(
                f"[From: {source.replace('_', ' ').title()}]\n{doc.page_content.strip()}"
            )

        return "\n\n---\n\n".join(context_parts)

    except Exception as e:
        print(f"[RAG] Retrieval error: {e}")
        return ""


def add_document(text: str, metadata: dict = None) -> None:
    """Dynamically add a new document chunk to the vector store."""
    from langchain_core.documents import Document
    vs = get_vectorstore()
    doc = Document(page_content=text, metadata=metadata or {})
    vs.add_documents([doc])
    print("[RAG] Document added to vector store.")
