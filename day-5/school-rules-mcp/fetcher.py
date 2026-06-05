"""Загрузка правил Школы 21 с applicant.21-school.ru."""

from __future__ import annotations

import html
import json
import re
import sys
from dataclasses import dataclass
from datetime import UTC, datetime

import httpx

from config import DATA_DIR, RULES_CACHE, RULES_SLUG, SITE_URL, SOURCE_URL, STRAPI_STATIC_PAGES_CHUNK_ID


@dataclass
class RulesDocument:
    title: str
    slug: str
    body: str
    url: str
    fetched_at: str


def _fetch_text(client: httpx.Client, url: str) -> str:
    response = client.get(url, follow_redirects=True, timeout=60.0)
    response.raise_for_status()
    return response.text


def _find_main_bundle_url(html_page: str) -> str:
    match = re.search(r'src="(/[^"]+\.bundle\.main\.js)"', html_page)
    if not match:
        raise RuntimeError("Не найден main.js бандл на главной странице")
    return f"{SITE_URL}{match.group(1)}"


def _find_static_pages_chunk_hash(main_js: str) -> str:
    pattern = rf'{STRAPI_STATIC_PAGES_CHUNK_ID}:"([a-f0-9]+)"'
    match = re.search(pattern, main_js)
    if not match:
        raise RuntimeError("Не найден hash chunk strapiStaticPages в main.js")
    return match.group(1)


def _clean_body(raw_body: str) -> str:
    text = raw_body.replace("\\n", "\n").replace("\\t", "\t").replace('\\"', '"')
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _extract_rules_page(chunk_js: str) -> RulesDocument:
    match = re.search(
        rf'"slug":"{re.escape(RULES_SLUG)}","body":"((?:\\.|[^"\\])*)"',
        chunk_js,
    )
    if not match:
        raise RuntimeError(f'Страница со slug "{RULES_SLUG}" не найдена в chunk')

    raw_body = json.loads(f'"{match.group(1)}"')
    body = _clean_body(raw_body)

    title_match = re.search(
        rf'"title":"((?:\\.|[^"\\])*)","slug":"{re.escape(RULES_SLUG)}"',
        chunk_js,
    )
    title = RULES_SLUG
    if title_match:
        title = json.loads(f'"{title_match.group(1)}"')

    fetched_at = datetime.now(UTC).isoformat()
    return RulesDocument(
        title=title,
        slug=RULES_SLUG,
        body=body,
        url=SOURCE_URL,
        fetched_at=fetched_at,
    )


def fetch_rules(force: bool = False) -> RulesDocument:
    """Загружает правила с сайта и сохраняет кэш в data/rules.md."""
    if RULES_CACHE.exists() and not force:
        return load_cached_rules()

    with httpx.Client(headers={"User-Agent": "school-rules-mcp/1.0"}) as client:
        home_html = _fetch_text(client, f"{SITE_URL}/")
        main_js_url = _find_main_bundle_url(home_html)
        main_js = _fetch_text(client, main_js_url)
        chunk_hash = _find_static_pages_chunk_hash(main_js)
        chunk_url = f"{SITE_URL}/{chunk_hash}.chunk.strapiStaticPages.js"
        chunk_js = _fetch_text(client, chunk_url)

    document = _extract_rules_page(chunk_js)
    save_rules_cache(document)
    return document


def save_rules_cache(document: RulesDocument) -> None:
    """Сохраняет документ правил в markdown-кэш."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    content = (
        f"---\n"
        f"title: {document.title}\n"
        f"slug: {document.slug}\n"
        f"url: {document.url}\n"
        f"fetched_at: {document.fetched_at}\n"
        f"---\n\n"
        f"{document.body}\n"
    )
    RULES_CACHE.write_text(content, encoding="utf-8")


def load_cached_rules() -> RulesDocument:
    """Читает правила из локального кэша."""
    if not RULES_CACHE.exists():
        raise FileNotFoundError(
            f"Кэш не найден: {RULES_CACHE}. Запустите: python indexer.py"
        )

    text = RULES_CACHE.read_text(encoding="utf-8")
    header_match = re.match(
        r"---\n"
        r"title: (?P<title>.*)\n"
        r"slug: (?P<slug>.*)\n"
        r"url: (?P<url>.*)\n"
        r"fetched_at: (?P<fetched_at>.*)\n"
        r"---\n\n"
        r"(?P<body>.*)\Z",
        text,
        flags=re.DOTALL,
    )
    if not header_match:
        raise ValueError(f"Некорректный формат кэша: {RULES_CACHE}")

    groups = header_match.groupdict()
    return RulesDocument(
        title=groups["title"],
        slug=groups["slug"],
        body=groups["body"].strip(),
        url=groups["url"],
        fetched_at=groups["fetched_at"],
    )


def main() -> None:
    try:
        document = fetch_rules(force=True)
        print(
            f"Загружено: {document.title} ({len(document.body)} символов)",
            file=sys.stderr,
        )
        print(f"Кэш: {RULES_CACHE}", file=sys.stderr)
    except Exception as exc:
        print(f"Ошибка загрузки: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
