"""Эмбеддинги через GigaChat API."""

from __future__ import annotations

from functools import lru_cache

from gigachat import GigaChat

from config import EMBED_BATCH_SIZE, get_gigachat_credentials


@lru_cache(maxsize=1)
def get_gigachat_client() -> GigaChat:
    """Создаёт клиент GigaChat с credentials из .env."""
    return GigaChat(
        credentials=get_gigachat_credentials(),
        verify_ssl_certs=False,
    )


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Строит эмбеддинги для списка текстов через GigaChat."""
    if not texts:
        return []

    client = get_gigachat_client()
    vectors: list[list[float]] = []

    for start in range(0, len(texts), EMBED_BATCH_SIZE):
        batch = texts[start : start + EMBED_BATCH_SIZE]
        response = client.embeddings(batch)
        vectors.extend(item.embedding for item in response.data)

    return vectors
