# School21 Rules MCP

FastMCP-сервер с инструментом `search_docs` для поиска по правилам Школы 21 с [applicant.21-school.ru/rules](https://applicant.21-school.ru/rules).

## Стек

- **FastMCP** (`stdio`) — протокол MCP для Cursor Agent
- **GigaChat Embeddings** — эмбеддинги через API (без Hugging Face)
- **ChromaDB** — локальный векторный индекс

## Установка

```powershell
cd day-5/school-rules-mcp
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# добавьте GIGACHAT_CREDENTIALS в .env
```

## Индексация

Первый запуск загружает правила с сайта и строит индекс:

```powershell
python indexer.py
```

Только загрузка с сайта (без индексации):

```powershell
python fetcher.py
```

## Запуск MCP-сервера

```powershell
python server.py
```

Проверка через MCP Inspector:

```powershell
npx @modelcontextprotocol/inspector python server.py
```

## Подключение в Cursor

Добавьте в `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "school21-rules": {
      "command": "python",
      "args": ["C:/Users/Ruslan/Documents/AI/Week1/day-5/school-rules-mcp/server.py"]
    }
  }
}
```

Используйте абсолютный путь. После изменения конфига перезапустите Cursor.

## Инструмент search_docs

**Когда вызывать:** вопросы о правилах Школы 21 — P2P, дисциплина, кампус, процедуры, санкции.

**Формат ответа:**

```python
[
    {
        "text": "...",
        "source": "rules",
        "score": 0.89,
        "chunk_id": 3
    }
]
```

## Структура

```
school-rules-mcp/
├── config.py       # настройки
├── embeddings.py   # GigaChat embeddings
├── fetcher.py      # загрузка rules с сайта
├── indexer.py      # chunking + ChromaDB
├── retrieval.py    # семантический поиск
├── server.py       # FastMCP-сервер
├── data/           # кэш rules.md (генерируется)
└── chroma_db/      # векторный индекс (генерируется)
```

## Настройки

| Переменная | По умолчанию | Описание |
|---|---|---|
| `GIGACHAT_CREDENTIALS` | — | Authorization Key GigaChat (обязательно) |
| `CHUNK_SIZE` | `512` | Размер чанка |
| `CHUNK_OVERLAP` | `50` | Перекрытие чанков |
| `SCORE_THRESHOLD` | `0.75` | Минимальный score |
| `TOP_K` | `5` | Число результатов |
| `EMBED_BATCH_SIZE` | `20` | Размер батча для GigaChat embeddings |
