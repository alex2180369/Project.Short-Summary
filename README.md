# FastAPI + React Site Analyzer

Бэкенд на FastAPI и фронтенд на React для анализа сайтов через LLM.

## Быстрый старт

1. Создайте виртуальное окружение:
  ```bash
   python -m venv .venv
  ```
2. Активируйте окружение:
  ```bash
   .venv\Scripts\activate
  ```
3. Установите зависимости:
  ```bash
   pip install -r requirements.txt
  ```
4. Создайте локальный файл окружения:
  ```bash
   copy .env.example .env
  ```
5. Запустите API локально:
  ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
  ```
6. Запустите фронтенд:
  ```bash
   cd frontend
   npm install
   npm run dev
  ```
7. Запустите тесты:
  ```bash
   pytest
  ```

## Структура

```text
AgentAI. Short Summary/
|-- .cursorignore
|-- .cursorrules
|-- .dockerignore
|-- .env.example
|-- .gitignore
|-- Backend-Dockerfile
|-- Frontend-Dockerfile
|-- README.md
|-- docker-compose.yml
|-- docker-compose.server.yml
|-- pyproject.toml
|-- requirements.txt
|-- setup-hourly-cron.sh
|-- update-containers.sh
|-- app/
    |-- __init__.py
|   |-- main.py
|   |-- routers/
|   |   |-- __init__.py
|   |   `-- analyze.py
|   |   `-- llm.py
|   `-- services/
|       |-- __init__.py
|       `-- llm_client.py
|-- frontend/
|   |-- src/
|   |   |-- App.jsx
|   |   |-- index.css
|   |   `-- main.jsx
|   |-- package.json
|   `-- index.html
|-- tests/
|   `-- test_llm_client.py
`-- src/
    |-- __init__.py
    |-- config.py
    |-- llm_client.py
    `-- main.py
```

## Что внутри

- `app/main.py` — точка входа FastAPI, CORS middleware, подключение роутеров.
- `app/routers/analyze.py` — POST-ручка `/analyze-site` с возвратом `final_analysis`.
- `app/routers/llm.py` — POST-ручки `/llm/chat`, `/llm/chat-with-system`, `/llm/chat-json`.
- `app/services/llm_client.py` — клиент для общения с LLM через Proxy API.
- `Backend-Dockerfile` — сборка контейнера backend на `python:3.11-slim`.
- `Frontend-Dockerfile` — сборка контейнера frontend на `node:20-alpine`.
- `docker-compose.yml` — запуск `backend` и `frontend` с пробросом портов `8000` и `5173`.
- `docker-compose.server.yml` — server-compose c образами из Docker Hub.
- `update-containers.sh` — проверка обновлений образов и перезапуск сервисов при изменениях.
- `setup-hourly-cron.sh` — установка cron-задачи на автообновление каждый час.
- `frontend/src/App.jsx` — UI для отправки ссылки, лоадер и анимированный рендер `final_analysis`.
- `.dockerignore` — исключает секреты и лишние файлы из Docker build context.
- `tests/test_llm_client.py` — базовые тесты `LLMClient`.
- `pyproject.toml` — базовая конфигурация `pytest` и `ruff`.
- `requirements.txt` — базовые зависимости.
- `.env.example` — шаблон переменных окружения без секретов.

## Переменные окружения

Используйте `.env.example` как шаблон для локального `.env`.
Секреты храните только в `.env` и не добавляйте их в код.

## Деплой на сервер (Docker Hub auto-update)

1. Убедитесь, что сервер видит образы:
   - `alex2180369/backend:latest`
   - `alex2180369/frontend:latest`
2. Запустите сервисы в фоне:
   ```bash
   docker compose -f docker-compose.server.yml up -d
   ```
3. Дайте права на запуск скриптов:
   ```bash
   chmod +x update-containers.sh setup-hourly-cron.sh
   ```
4. Настройте обновление контейнеров каждый час:
   ```bash
   ./setup-hourly-cron.sh
   ```
5. Ручной запуск проверки обновлений:
   ```bash
   ./update-containers.sh
   ```