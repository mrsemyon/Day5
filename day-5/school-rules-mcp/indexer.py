"""Индексация правил Школы 21 в ChromaDB."""

from __future__ import annotations

import sys

import chromadb

from config import (
    CHROMA_DIR,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    COLLECTION_NAME,
    RULES_CACHE,
    RULES_SLUG,
)
from embeddings import embed_texts
from fetcher import fetch_rules, load_cached_rules


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Разбивает текст на перекрывающиеся чанки."""
    if not text:
        return []

    chunks: list[str] = []
    start = 0
    while start < len(text):
        chunks.append(text[start : start + size])
        start += size - overlap
    return chunks


def get_chroma_client() -> chromadb.PersistentClient:
    """Возвращает клиент ChromaDB с локальным хранилищем."""
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(
        path=str(CHROMA_DIR),
        settings=chromadb.Settings(anonymized_telemetry=False),
    )


def index_rules(force_fetch: bool = False) -> int:
    """Загружает правила, чанкует и сохраняет в ChromaDB."""
    if force_fetch or not RULES_CACHE.exists():
        document = fetch_rules(force=True)
    else:
        document = load_cached_rules()

    chunks = chunk_text(document.body)
    if not chunks:
        raise RuntimeError("Документ правил пуст — нечего индексировать")

    vectors = embed_texts(chunks)

    client = get_chroma_client()
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )
    collection.add(
        documents=chunks,
        embeddings=vectors,
        ids=[str(index) for index in range(len(chunks))],
        metadatas=[
            {
                "source": RULES_SLUG,
                "chunk_id": index,
                "url": document.url,
            }
            for index in range(len(chunks))
        ],
    )
    return len(chunks)


def ensure_index() -> int:
    """Создаёт индекс, если коллекция отсутствует или пуста."""
    client = get_chroma_client()
    try:
        collection = client.get_collection(COLLECTION_NAME)
        if collection.count() > 0:
            return collection.count()
    except Exception:
        pass

    try:
        load_cached_rules()
    except FileNotFoundError:
        fetch_rules(force=True)

    return index_rules(force_fetch=False)


def main() -> None:
    try:
        count = index_rules(force_fetch=True)
        print(f"Проиндексировано чанков: {count}", file=sys.stderr)
        print(f"ChromaDB: {CHROMA_DIR}", file=sys.stderr)
    except Exception as exc:
        print(f"Ошибка индексации: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
