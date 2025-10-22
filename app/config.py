import os

DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+psycopg2://postgres:password@localhost:5432/postgres')
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
ALLOWED_ORIGINS = os.getenv('ALLOWED_ORIGINS', '')

# Keep a copy of DATABASE_URL for alembic/env.py to use
DATABASE_URL_SYNC = DATABASE_URL
