#!/usr/bin/env python3
"""MCP-сервер поиска по правилам Школы 21."""

from __future__ import annotations

import sys
from typing import Any

from mcp.server.fastmcp import FastMCP

from retrieval import search

mcp = FastMCP(
    "school21-rules",
    instructions=(
        "Поиск по официальным правилам Школы 21 (https://applicant.21-school.ru/rules). "
        "Используй search_docs для вопросов о P2P, поведении, кампусе, дисциплине и процедурах."
    ),
)


@mcp.tool(
    name="search_docs",
    description=(
        "Ищи этот инструмент, когда нужна информация из правил Школы 21: "
        "peer-to-peer обучение, запреты, дисциплина, кампус, процедуры, санкции. "
        "Передай поисковый запрос на русском или английском. "
        "Возвращает релевантные фрагменты с источником и score."
    ),
)
def search_docs(query: str) -> list[dict[str, Any]] | str:
    """Семантический поиск по правилам applicant.21-school.ru/rules."""
    try:
        results = search(query)
        if not results:
            return "Релевантные фрагменты не найдены. Попробуйте переформулировать запрос."
        return results
    except Exception as exc:
        return f"Ошибка поиска: {exc}"


def main() -> None:
    try:
        mcp.run(transport="stdio")
    except Exception as exc:
        print(f"Ошибка MCP-сервера: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
