# MIREA Debts (РСБО-01-24)

Минимальный проект для деплоя на Render + Neon PostgreSQL.

## Файлы
- `requirements.txt` — зависимости (FastAPI, Uvicorn, psycopg v3)
- `Procfile` — команда запуска для Render
- `app/main.py` — бэкенд (отдаёт `/` и `/api/*`)
- `app/static/index.html` — фронтенд

## Запуск на Render
1. Залейте эти файлы в репозиторий GitHub (в корень репозитория).
2. На Render создайте **Web Service** из этого репозитория.
3. В **Environment Variables** добавьте `DATABASE_URL` из Neon (с `sslmode=require`).
4. После деплоя проверьте `/health` и главную страницу `/`.
