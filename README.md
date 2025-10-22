# Backend for Telegram Mini App Registration

Проект на FastAPI + PostgreSQL + Alembic для хранения init data и ответов из анкеты (Telegram Mini App).

Коротко:
- Две основные ручки API: `/api/init` для сохранения init data от Telegram и `/api/submit` для сохранения ответов анкеты (JSONB).
- Webhook endpoint `/webhook/telegram` для приёма команд и отправки сообщений через бота (например при /start).

Переменные окружения (пример .env):

- DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/dbname
- TELEGRAM_BOT_TOKEN=...

Запуск локально:

1. Установить зависимости:
```
pip install -r requirements.txt
```
2. Запустить миграции alembic (см. alembic/):
```
alembic upgrade head
```
3. Запустить сервер в режиме разработки:
```
uvicorn app.main:app --reload
```

Примеры вызовов:

POST /api/init — сохраняет init data JSON
POST /api/submit — сохраняет ответы анкеты, {"user_id": ..., "answers": {...}}

## Deployment (nginx-proxy + Let's Encrypt)

В репозитории есть `docker-compose.yml`, который использует `jwilder/nginx-proxy` и `nginxproxy/acme-companion` для автоматического получения TLS сертификатов.

Короткая инструкция для Ubuntu 22.04 VPS:

1) Настройте DNS A-запись: `VIRTUAL_HOST` (например `api.example.com`) -> IP вашего сервера.

2) Установите Docker и Docker Compose:

```powershell
sudo apt update; sudo apt install -y ca-certificates curl gnupg lsb-release
curl -fsSL https://get.docker.com -o get-docker.sh; sudo sh get-docker.sh
sudo usermod -aG docker $USER
sudo apt install -y docker-compose
```

3) В корне репо создайте `.env` на основе `.env.example` и заполните значения (VIRTUAL_HOST, LETSENCRYPT_EMAIL и т.д.).

4) Запустите стек:

```powershell
docker compose up -d
```

5) Убедитесь, что `nginx-proxy` и companion получили сертификат (логи контейнера `nginx-proxy-letsencrypt`).

Примечания:
- Откройте порты 80 и 443 на сервере.
- Для локальной разработки можно использовать ngrok и временно указать VIRTUAL_HOST равным ngrok-домену.
- Не забудьте настроить CORS в `app/main.py` для домена GitHub Pages фронта.

