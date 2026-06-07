# Web AI Assistant — ИИ-ассистент для дисциплин web-разработки

Учебный проект кафедры ИСТ ДГТУ: веб-приложение с ИИ-ассистентом, который помогает студентам изучать
HTML/CSS/JavaScript/Vue — отвечает на вопросы (с опорой на собственную базу знаний по RAG-схеме),
проверяет и рецензирует код, показывает live-превью HTML.

Полное описание идеи, целей и технологического стека — в [`project_plan.md`](project_plan.md).

## Возможности

- **Чат с ассистентом** — потоковые (SSE) ответы на вопросы по веб-разработке с опорой на корпус
  знаний (RAG: ChromaDB + sentence-transformers).
- **Проверка кода** — линтинг (HTML/CSS/JS) и развёрнутая рецензия кода от LLM в потоковом режиме.
- **Редактор + превью** — редактор на Monaco Editor с живым предпросмотром HTML в `iframe`.
- **База знаний** — загрузка собственных материалов (`.jsonl` с готовыми чанками или `.txt`) для
  пополнения корпуса, на основе которого строятся ответы ассистента.
- **Гибкий выбор LLM-провайдера** — GigaChat (Sber), YandexGPT или локальный Ollama — переключается
  одной переменной окружения.

## Структура проекта

```
web-ai-assistant/
├── backend/                      # FastAPI-приложение
│   ├── app/
│   │   ├── main.py               # точка входа FastAPI, роуты, CORS, /health
│   │   ├── config.py             # настройки (pydantic-settings, читает .env из корня проекта)
│   │   ├── api/routes/
│   │   │   ├── ask.py            # POST /ask     — SSE чат с RAG
│   │   │   ├── review.py         # POST /review  — SSE проверка/рецензия кода
│   │   │   └── upload.py         # POST /upload, GET /stats — загрузка корпуса и статистика
│   │   ├── llm/
│   │   │   ├── provider.py       # унифицированный стрим к GigaChat / YandexGPT / Ollama (httpx)
│   │   │   └── prompts.py        # системные промпты (RU, ориентированы на учебный контекст ДГТУ)
│   │   ├── rag/
│   │   │   ├── embeddings.py     # модель эмбеддингов (sentence-transformers, e5-префиксы)
│   │   │   ├── chunker.py        # разбиение текста/документов на чанки
│   │   │   └── pipeline.py       # работа с ChromaDB: индексация, поиск, сборка промпта
│   │   └── code_review/
│   │       └── linter.py         # запуск линтеров (html-validate, stylelint) через subprocess
│   ├── tests/                    # pytest + pytest-asyncio тесты API
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                     # Vue 3 + Vite SPA
│   ├── src/
│   │   ├── App.vue               # корневой компонент, вкладки (Чат / Редактор / База знаний)
│   │   ├── api/index.js          # клиент API: SSE-парсер, askStream/reviewStream/upload/stats
│   │   ├── stores/chat.js        # Pinia-хранилище состояния чата
│   │   └── components/
│   │       ├── ChatWindow.vue    # окно чата (рендер Markdown, подсветка кода)
│   │       ├── CodeEditor.vue    # редактор на Monaco Editor
│   │       └── PreviewPane.vue   # живое превью HTML в iframe
│   ├── package.json
│   ├── vite.config.js
│   └── Dockerfile
│
├── data/
│   └── corpus/                   # исходные материалы для базы знаний (для скриптов сбора корпуса)
│
├── docker-compose.yml            # backend + frontend + nginx в контейнерах
├── nginx.conf                    # реверс-прокси с настройками для SSE (буферизация отключена)
├── .env.example                  # шаблон переменных окружения
├── dev-start.ps1                 # вспомогательный PowerShell-скрипт запуска для разработки
└── project_plan.md               # план проекта и описание технологического стека
```

## Технологический стек

**Backend:** FastAPI, Uvicorn, SSE (`sse-starlette`), httpx (прямые вызовы к LLM-провайдерам без
LangChain/SDK), ChromaDB (векторная БД, `PersistentClient`), sentence-transformers
(`intfloat/multilingual-e5-large`), pydantic-settings, pytest.

**Frontend:** Vue 3 (Composition API), Vite, Pinia, Monaco Editor, Bootstrap 5, markdown-it,
highlight.js.

**LLM-провайдеры (переключаются через `LLM_PROVIDER`):**
- `gigachat` — GigaChat Pro (Sber, OAuth2 + потоковые chat completions);
- `yandexgpt` — YandexGPT (`completionStream`);
- `ollama` — локальный инференс через [Ollama](https://ollama.com/) (по умолчанию модель `mistral`).

**Инфраструктура:** Docker / docker-compose, Nginx (реверс-прокси с поддержкой SSE).

## Развёртывание

### Вариант 1 — локальный запуск (для разработки)

#### Требования
- Python 3.12+
- Node.js 18+ (и npm)
- Для эмбеддингов на Windows: [Microsoft Visual C++ Redistributable 2015–2022 (x64)](https://learn.microsoft.com/cpp/windows/latest-supported-vc-redist) — нужен для `torch`/`onnxruntime`
- Один из LLM-провайдеров:
  - **Ollama** (проще всего для локальной разработки): установить с [ollama.com](https://ollama.com/),
    выполнить `ollama pull mistral`, локальный сервер поднимется на `http://localhost:11434`;
  - либо ключи доступа к **GigaChat** (`GIGACHAT_CREDENTIALS`) или **YandexGPT** (`YANDEX_API_KEY`,
    `YANDEX_FOLDER_ID`).

#### Шаги

1. Скопировать файл окружения и настроить провайдера:

   ```powershell
   Copy-Item .env.example .env
   ```

   В `.env` указать `LLM_PROVIDER` (`gigachat` | `yandexgpt` | `ollama`) и соответствующие
   учётные данные/настройки модели (см. комментарии в `.env.example`).

2. Установить зависимости backend и запустить сервер (из папки `backend/`):

   ```powershell
   pip install -r backend/requirements.txt
   cd backend
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   Backend будет доступен на `http://localhost:8000` (Swagger-документация — `/docs`).

3. Установить зависимости и запустить frontend (из папки `frontend/`):

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

   Frontend будет доступен на `http://localhost:5173`.

4. (Опционально) можно воспользоваться вспомогательным скриптом `dev-start.ps1`, который
   автоматизирует шаги 2–3 и открывает backend/frontend в отдельных окнах PowerShell.

### Вариант 2 — через Docker Compose (рекомендуется для прод/демо-окружения)

Требуется только Docker и Docker Compose. Перед запуском создать `.env` в корне проекта
(на основе `.env.example`) с настройками выбранного LLM-провайдера.

```bash
docker compose up --build -d
```

После сборки и запуска:
- Frontend (через Nginx): `http://localhost`
- Backend API: `http://localhost:8000`

Nginx проксирует запросы к API и настроен на работу с потоковыми SSE-ответами
(буферизация ответов отключена — см. `nginx.conf`).

### Проверка работоспособности

```bash
curl http://localhost:8000/health
# {"status":"ok","provider":"ollama"}
```

## Загрузка базы знаний

Во вкладке «База знаний» можно загрузить:
- `.jsonl` — файл с готовыми чанками (каждая строка — JSON-объект с текстом фрагмента);
- `.txt` — обычный текст, который будет автоматически разбит на чанки (`CHUNK_SIZE`/`CHUNK_OVERLAP`
  в `.env`) и проиндексирован в ChromaDB.

Эти материалы используются ассистентом как контекст при формировании ответов (RAG).

## Тесты

```bash
cd backend
pytest
```

## Переменные окружения

Полный перечень — в [`.env.example`](.env.example). Ключевые группы настроек:
- `LLM_PROVIDER`, `GIGACHAT_*`, `YANDEX_*`, `OLLAMA_*` — выбор и настройка LLM-провайдера;
- `EMBEDDING_MODEL`, `EMBEDDING_DEVICE` — модель эмбеддингов и устройство для инференса;
- `CHROMA_PATH`, `CHROMA_COLLECTION` — путь и имя коллекции векторной БД;
- `API_HOST`, `API_PORT`, `CORS_ORIGINS` — параметры backend-сервера;
- `CHUNK_SIZE`, `CHUNK_OVERLAP`, `RAG_TOP_K` — параметры разбиения текста и поиска по базе знаний.
