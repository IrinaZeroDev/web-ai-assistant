from __future__ import annotations
import chromadb
from chromadb.config import Settings as ChromaSettings
from app.config import settings
from app.rag.embeddings import embed_texts, embed_query
from app.rag.chunker import chunk_documents
from app.llm.prompts import SYSTEM_PROMPT, RAG_PROMPT_TEMPLATE


def _get_collection() -> chromadb.Collection:
    client = chromadb.PersistentClient(
        path=settings.chroma_path,
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    return client.get_or_create_collection(
        name=settings.chroma_collection,
        metadata={"hnsw:space": "cosine"},
    )


def add_documents(docs: list[dict]) -> int:
    """Добавляет документы в ChromaDB. Возвращает количество добавленных чанков."""
    chunks = chunk_documents(docs)
    if not chunks:
        return 0

    collection = _get_collection()
    texts = [c["text"] for c in chunks]
    embeddings = embed_texts(texts)
    ids = [f"{c['source']}_{c['chunk_id']}" for c in chunks]
    metadatas = [{"source": c["source"], "title": c["title"]} for c in chunks]

    collection.upsert(ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)
    return len(chunks)


def retrieve(query: str, top_k: int | None = None) -> list[dict]:
    """Ищет top_k релевантных чанков по косинусному сходству."""
    k = top_k or settings.rag_top_k
    collection = _get_collection()

    if collection.count() == 0:
        return []

    query_emb = embed_query(query)
    results = collection.query(
        query_embeddings=[query_emb],
        n_results=min(k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        chunks.append({"text": doc, "source": meta.get("source", ""), "title": meta.get("title", ""), "score": 1 - dist})
    return chunks


def build_prompt(query: str, chunks: list[dict]) -> str:
    if chunks:
        context_parts = []
        for i, c in enumerate(chunks, 1):
            title = c["title"] or c["source"]
            context_parts.append(f"[{i}] {title}\n{c['text']}")
        context = "\n\n".join(context_parts)
    else:
        context = "База знаний пуста. Отвечай на основе общих знаний о web-разработке."

    return RAG_PROMPT_TEMPLATE.format(
        system=SYSTEM_PROMPT,
        context=context,
        question=query,
    )


def collection_stats() -> dict:
    col = _get_collection()
    return {"collection": settings.chroma_collection, "count": col.count()}
