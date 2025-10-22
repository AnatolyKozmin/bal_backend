import pytest
from types import SimpleNamespace

from httpx import AsyncClient

from app import main, crud


@pytest.mark.asyncio
async def test_api_init_calls_create_init_and_returns(monkeypatch):
    payload = {"telegram_user_id": "12345", "init_data": {"foo": "bar"}}

    async def fake_create_init(db, init):
        # return an object compatible with Pydantic orm_mode
        return SimpleNamespace(id=1, telegram_user_id=init.telegram_user_id, init_data=init.init_data, answers=None)

    monkeypatch.setattr(crud, 'create_init', fake_create_init)

    async with AsyncClient(app=main.app, base_url='http://test') as ac:
        resp = await ac.post('/api/init', json=payload)

    assert resp.status_code == 200
    data = resp.json()
    assert data['id'] == 1
    assert data['telegram_user_id'] == '12345'
    assert data['init_data'] == {'foo': 'bar'}


@pytest.mark.asyncio
async def test_api_submit_calls_submit_answers_and_returns(monkeypatch):
    payload = {"telegram_user_id": "12345", "answers": {"q1": "yes"}}

    async def fake_submit_answers(db, data):
        return SimpleNamespace(id=2, telegram_user_id=data.telegram_user_id, init_data=None, answers=data.answers)

    monkeypatch.setattr(crud, 'submit_answers', fake_submit_answers)

    async with AsyncClient(app=main.app, base_url='http://test') as ac:
        resp = await ac.post('/api/submit', json=payload)

    assert resp.status_code == 200
    data = resp.json()
    assert data['id'] == 2
    assert data['answers'] == {'q1': 'yes'}


@pytest.mark.asyncio
async def test_webhook_start_sends_message(monkeypatch):
    # Ensure TELEGRAM_BOT_TOKEN is present
    monkeypatch.setattr(main, 'TELEGRAM_BOT_TOKEN', 'fake_token')

    posted = []

    class DummyClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def post(self, url, json):
            posted.append((url, json))
            return SimpleNamespace(status_code=200)

    import httpx
    monkeypatch.setattr(httpx, 'AsyncClient', DummyClient)

    payload = {"message": {"text": "/start", "chat": {"id": 999}}}

    async with AsyncClient(app=main.app, base_url='http://test') as ac:
        resp = await ac.post('/webhook/telegram', json=payload)

    assert resp.status_code == 200
    assert len(posted) == 1
    url, body = posted[0]
    assert 'sendMessage' in url
    assert body['chat_id'] == 999
