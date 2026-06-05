"""Семантический поиск по правилам Школы 21."""

from __future__ import annotations

from typing import Any

from config import COLLECTION_NAME, SCORE_THRESHOLD, TOP_K
from embeddings import embed_texts
from indexer import ensure_index, get_chroma_client


def _get_collection():
    ensure_index()
    client = get_chroma_client()
    return client.get_collection(COLLECTION_NAME)


def search(
    query: str,
    top_k: int = TOP_K,
    threshold: float = SCORE_THRESHOLD,
) -> list[dict[str, Any]]:
    """Ищет релевантные фрагменты правил по запросу."""
    query = query.strip()
    if not query:
        return []

    collection = _get_collection()
    query_vector = embed_texts([query])[0]

    hits = collection.query(
        query_embeddings=[query_vector],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    documents = hits.get("documents", [[]])[0]
    metadatas = hits.get("metadatas", [[]])[0]
    distances = hits.get("distances", [[]])[0]

    results: list[dict[str, Any]] = []
    for document, metadata, distance in zip(documents, metadatas, distances, strict=True):
        score = round(1 - distance, 4)
        if score < threshold:
            continue

        results.append(
            {
                "text": document,
                "source": metadata.get("source", "rules"),
                "score": score,
                "chunk_id": metadata.get("chunk_id", 0),
            }
        )

    return results
