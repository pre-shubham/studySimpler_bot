
import pytest

from httpx import (
    ASGITransport,
    AsyncClient
)

from app.api import app

from app.config import (
    INTERNAL_API_KEY,
    ADMIN_API_KEY
)


@pytest.mark.asyncio
async def test_health():

    async with AsyncClient(

        transport=ASGITransport(app=app),

        base_url="http://test"

    ) as client:

        response = await client.get(
            "/health"
        )

    assert response.status_code == 200

    assert response.json()["status"] == "healthy"

    assert "X-Request-ID" in response.headers


@pytest.mark.asyncio
async def test_missing_api_key():

    async with AsyncClient(

        transport=ASGITransport(app=app),

        base_url="http://test"

    ) as client:

        response = await client.get(
            "/api/v1/subjects"
        )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_invalid_api_key():

    async with AsyncClient(

        transport=ASGITransport(app=app),

        base_url="http://test"

    ) as client:

        response = await client.get(

            "/api/v1/subjects",

            headers={
                "X-API-Key": "invalid-key"
            }
        )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_subjects():

    assert INTERNAL_API_KEY

    async with AsyncClient(

        transport=ASGITransport(app=app),

        base_url="http://test"

    ) as client:

        response = await client.get(

            "/api/v1/subjects",

            headers={
                "X-API-Key": INTERNAL_API_KEY
            }
        )

    assert response.status_code == 200

    assert response.json()["total"] > 0


@pytest.mark.asyncio
async def test_invalid_chat_request():

    async with AsyncClient(

        transport=ASGITransport(app=app),

        base_url="http://test"

    ) as client:

        response = await client.post(

            "/api/v1/chat",

            headers={
                "X-API-Key": INTERNAL_API_KEY
            },

            json={
                "telegram_id": -1,
                "question": ""
            }
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_whitespace_question():

    async with AsyncClient(

        transport=ASGITransport(app=app),

        base_url="http://test"

    ) as client:

        response = await client.post(

            "/api/v1/chat",

            headers={
                "X-API-Key": INTERNAL_API_KEY
            },

            json={
                "telegram_id": 123456789,
                "question": "   "
            }
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_admin_rejects_internal_key():

    async with AsyncClient(

        transport=ASGITransport(app=app),

        base_url="http://test"

    ) as client:

        response = await client.get(

            "/api/v1/admin/stats",

            headers={
                "X-Admin-Key": INTERNAL_API_KEY
            }
        )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_unknown_subject():

    async with AsyncClient(

        transport=ASGITransport(app=app),

        base_url="http://test"

    ) as client:

        response = await client.get(

            "/api/v1/subjects/unknown/topics",

            headers={
                "X-API-Key": INTERNAL_API_KEY
            }
        )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_chat_quota_exceeded(monkeypatch):

    from app.routers import chat as chat_router

    from app.utils.learning import QuotaExceeded

    async def fake_get_user(telegram_id):

        return {
            "telegram_id": telegram_id,
            "is_active": True
        }

    async def fake_learning_task(
        telegram_id,
        task
    ):

        raise QuotaExceeded()

    monkeypatch.setattr(
        chat_router,
        "get_user",
        fake_get_user
    )

    monkeypatch.setattr(
        chat_router,
        "run_learning_task",
        fake_learning_task
    )

    async with AsyncClient(

        transport=ASGITransport(app=app),

        base_url="http://test"

    ) as client:

        response = await client.post(

            "/api/v1/chat",

            headers={
                "X-API-Key": INTERNAL_API_KEY
            },

            json={
                "telegram_id": 123456789,
                "question": "Explain stacks"
            }
        )

    assert response.status_code == 429
