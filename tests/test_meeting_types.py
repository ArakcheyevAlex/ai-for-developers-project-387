from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from generated.sdk.api.default import create_meeting_type

from .contract import assert_contract

URL = "/api/meeting-types"
TYPE = {
    "id": "call-1",
    "name": "Звонок",
    "description": "План проекта",
    "duration_minutes": 17,
}


def test_create_meeting_type() -> None:
    with TestClient(app) as client:
        body = {key: f" {v} " if isinstance(v, str) else v for key, v in TYPE.items()}
        response = client.post(URL, json=body)
        assert_contract(response, URL, 201)
        assert response.json() == TYPE
        assert client.get(URL).json() == [TYPE]


def test_boundaries_and_order() -> None:
    first = dict(TYPE, id="z", name="Я", description="!", duration_minutes=1)
    last = dict(
        TYPE, id="a" * 64, name="А" * 100, description="Б" * 1000, duration_minutes=1440
    )
    with TestClient(app) as client:
        for item in (first, last):
            response = client.post(URL, json=item)
            assert_contract(response, URL, 201)
            assert response.json() == item
        assert client.get(URL).json() == [first, last]
        for path in ("/meetings", "/admin/meetings"):
            html = client.get(path).text
            assert html.index("Я") < html.index("А" * 100)
            assert "Б" * 1000 in html
            assert "1440 мин" in html


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("id", " "),
        ("id", "a" * 65),
        ("id", "A"),
        ("id", "а"),
        ("id", "a_b"),
        ("name", " "),
        ("name", "x" * 101),
        ("description", "\t"),
        ("description", "x" * 1001),
        ("duration_minutes", 0),
        ("duration_minutes", 1441),
        ("duration_minutes", True),
        ("duration_minutes", 1.1),
        ("duration_minutes", "17"),
    ],
)
def test_invalid_field(field: str, value: object) -> None:
    with TestClient(app) as client:
        assert client.post(URL, json=dict(TYPE, id="original")).status_code == 201
        response = client.post(URL, json={**TYPE, field: value})
        assert_contract(response, URL, 422)
        assert response.json()["code"] == "validation_error"
        assert [e["field"] for e in response.json()["errors"]] == [field]
        assert client.get(URL).json() == [dict(TYPE, id="original")]


def test_required_fields() -> None:
    with TestClient(app) as client:
        response = client.post(URL, json={})
        assert_contract(response, URL, 422)
        assert {e["field"] for e in response.json()["errors"]} == set(TYPE)


def test_admin_uses_sdk_and_shows_errors() -> None:
    with (
        TestClient(app) as client,
        patch.object(
            create_meeting_type,
            "asyncio_detailed",
            wraps=create_meeting_type.asyncio_detailed,
        ) as sdk,
    ):
        html = client.post("/admin/meetings", data=TYPE).text
        sdk.assert_awaited_once()
        assert "План проекта" in html
        duplicate = dict(TYPE, id=" call-1 ", name="Изменено")
        response = client.post(URL, json=duplicate)
        assert_contract(response, URL, 409)
        assert response.json()["code"] == "meeting_type_exists"
        html = client.post("/admin/meetings", data=duplicate).text
        assert response.json()["message"] in html
        invalid = dict(TYPE, id="other", duration_minutes="1.5")
        assert "Неверное значение" in client.post("/admin/meetings", data=invalid).text
        assert client.get(URL).json() == [TYPE]
        assert client.post(URL, json=dict(TYPE, id="other")).status_code == 201


def test_storage_unavailable(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    with TestClient(app) as client:
        assert client.post(URL, json=TYPE).status_code == 201
        with monkeypatch.context() as broken:
            broken.setenv("CALENDAR_DB", str(tmp_path))
            item = dict(TYPE, id="other")
            response = client.post(URL, json=item)
            assert_contract(response, URL, 503)
            assert response.json()["code"] == "service_unavailable"
            html = client.post("/admin/meetings", data=item).text
            assert response.json()["message"] in html
        assert client.get(URL).json() == [TYPE]
