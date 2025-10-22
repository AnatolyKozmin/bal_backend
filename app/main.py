from fastapi import FastAPI, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from . import db, crud, schemas
from .config import TELEGRAM_BOT_TOKEN, ALLOWED_ORIGINS
from typing import TYPE_CHECKING
from fastapi.middleware.cors import CORSMiddleware

if TYPE_CHECKING:
    import httpx

app = FastAPI()

# Configure CORS origins from environment variable ALLOWED_ORIGINS (comma-separated)
origins = []
if ALLOWED_ORIGINS:
    origins = [o.strip() for o in ALLOWED_ORIGINS.split(',') if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or [],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get('/health')
async def health():
    return {'status': 'ok'}


@app.get('/ready')
async def ready():
    # простая проверка подключения к БД
    try:
        async with db.engine.connect() as conn:
            await conn.execute("SELECT 1")
        return {'status': 'ready'}
    except Exception:
        raise HTTPException(status_code=503, detail='db-unavailable')


@app.post('/api/init', response_model=schemas.RegistrationOut)
async def api_init(payload: schemas.InitData, db_session: AsyncSession = Depends(db.get_db)):
    reg = await crud.create_init(db_session, payload)
    return reg


@app.post('/api/submit', response_model=schemas.RegistrationOut)
async def api_submit(payload: schemas.SubmitData, db_session: AsyncSession = Depends(db.get_db)):
    reg = await crud.submit_answers(db_session, payload)
    return reg


@app.post('/webhook/telegram')
async def telegram_webhook(request: Request):
    data = await request.json()
    # Простая обработка: если команда /start — отправим сообщение с кнопкой на TMA
    # Ожидаем, что это update от Telegram с полем message.text
    text = None
    if 'message' in data and 'text' in data['message']:
        text = data['message']['text']
        chat_id = data['message']['chat']['id']
    else:
        return {'status': 'ignored'}

    if text.strip().startswith('/start') and TELEGRAM_BOT_TOKEN:
        import httpx

        url = f'https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage'
        # Кнопка, открывающая Mini App — отправим url-кнопку. Для TMA обычно используется inline keyboard с url.
        keyboard = {
            'inline_keyboard': [[{'text': 'Open Mini App', 'url': 'https://t.me/your_mini_app_link'}]]
        }
        async with httpx.AsyncClient() as client:
            await client.post(url, json={'chat_id': chat_id, 'text': 'Открой анкету:', 'reply_markup': keyboard})

    return {'status': 'ok'}
