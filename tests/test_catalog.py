from pathlib import Path
from unittest.mock import patch

import httpx2
import pytest
from fastapi.testclient import TestClient
from jsonschema import ValidationError

from app.main import app
from app.storage import database
from generated.sdk.api.default import list_meeting_types

from .contract import assert_contract
from .test_app import link_to

URL = "/api/meeting-types"


def test_empty_catalog() -> None:
    with TestClient(app) as client:
        response = client.get("/api/meeting-types")
        assert_contract(response, URL, 200)
        assert response.json() == []
        assert "Пока нет доступных типов встреч" in client.get("/meetings").text


def test_catalog_uses_sdk_and_api() -> None:
    with database() as db, db:
        db.executemany(
            "INSERT INTO meeting_types (id, name, description, duration_minutes) "
            "VALUES (?, ?, ?, ?)",
            [("z-long", "День", "Практика", 600), ("a-call", "Звонок", "Итоги", 17)],
        )
    with TestClient(app) as client:
        response = client.get(URL)
        assert_contract(response, URL, 200)
        assert [item["id"] for item in response.json()] == ["z-long", "a-call"]
        requests = []
        send = httpx2.ASGITransport.handle_async_request

        async def observe(
            transport: httpx2.ASGITransport, request: httpx2.Request
        ) -> httpx2.Response:
            requests.append((request.method, request.url.path))
            return await send(transport, request)

        with (
            patch.object(
                list_meeting_types,
                "asyncio_detailed",
                wraps=list_meeting_types.asyncio_detailed,
            ) as sdk,
            patch.object(httpx2.ASGITransport, "handle_async_request", observe),
        ):
            html = client.get("/meetings").text
        sdk.assert_awaited_once()
        assert requests == [("GET", URL)]
        assert html.index("День") < html.index("Звонок")
        for item in response.json():
            assert item["name"] in html
            assert item["description"] in html
            assert f"{item['duration_minutes']} мин" in html
            assert f"/meetings/{item['id']}/slots" in html
        assert html.count("Выбрать время") == 2


def test_duration_required() -> None:
    response = httpx2.Response(
        200,
        request=httpx2.Request("GET", URL),
        json=[{"id": "call", "name": "Звонок", "description": "Итоги"}],
    )
    with pytest.raises(ValidationError, match="duration_minutes"):
        assert_contract(response, URL, 200)


def test_retry_after_storage_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with TestClient(app) as client:
        with monkeypatch.context() as broken:
            broken.setenv("CALENDAR_DB", str(tmp_path))
            response = client.get(URL)
            assert_contract(response, URL, 503)
            assert response.json()["code"] == "service_unavailable"
            html = client.get("/meetings").text
            assert "Не удалось загрузить каталог" in html
            assert "Пока нет доступных" not in html

        with database() as db, db:
            db.execute(
                "INSERT INTO meeting_types (id, name, description, duration_minutes) "
                "VALUES ('call', 'Звонок', 'Итоги', 17)"
            )
        assert "Итоги" in client.get(link_to(html, "Попробовать снова")).text


@pytest.mark.parametrize("status, body", [(502, []), (200, [{}]), (200, {})])
def test_unexpected_api_response(status: int, body: object) -> None:
    with (
        TestClient(app) as client,
        patch.object(
            httpx2.AsyncClient,
            "request",
            return_value=httpx2.Response(status, json=body),
        ),
    ):
        html = client.get("/meetings").text
        assert "Не удалось загрузить каталог" in html
        assert "Пока нет доступных" not in html
