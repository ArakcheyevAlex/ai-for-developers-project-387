from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from threading import Barrier
from unittest.mock import patch

import httpx2
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schedule import MOSCOW
from app.storage import database
from generated.sdk.api.default import create_booking, list_upcoming_bookings

from .contract import assert_contract

URL = "/api/bookings"
HOUR = {
    "meeting_type_id": "hour",
    "start": "2026-01-06T10:00:00+03:00",
    "guest_name": "Анна",
    "guest_email": "anna@example.org",
}
SHORT = {
    "meeting_type_id": "short",
    "start": "2026-01-06T10:30:00+03:00",
    "guest_name": "Пётр",
    "guest_email": "peter@example.org",
}


@pytest.fixture(autouse=True)
def calendar(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "app.slots.calendar_now", lambda: datetime(2026, 1, 5, 9, tzinfo=MOSCOW)
    )
    with TestClient(app) as client:
        for key, minutes in [("hour", 60), ("short", 30)]:
            response = client.post(
                "/api/meeting-types",
                json={
                    "id": key,
                    "name": key.title(),
                    "description": "Описание",
                    "duration_minutes": minutes,
                },
            )
            assert response.status_code == 201


def test_upcoming_bookings(monkeypatch: pytest.MonkeyPatch) -> None:
    upcoming = f"{URL}/upcoming"
    with TestClient(app) as client:
        later = client.post(URL, json={**SHORT, "start": "2026-01-06T14:00:00+03:00"})
        earlier = client.post(URL, json=HOUR)
        assert later.status_code == earlier.status_code == 201

        response = client.get(upcoming)
        assert_contract(response, upcoming, 200)
        assert response.json() == [earlier.json(), later.json()]

        for hour, expected in [(13, [later.json()]), (14, [])]:
            now = datetime(2026, 1, 6, hour, tzinfo=MOSCOW)
            with patch("app.slots.calendar_now", return_value=now):
                response = client.get(upcoming)
            assert_contract(response, upcoming, 200)
            assert response.json() == expected

        with database() as db:
            assert db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 2

        monkeypatch.setenv("CALENDAR_DB", ".")
        response = client.get(upcoming)
        assert_contract(response, upcoming, 503)
        assert response.json()["code"] == "service_unavailable"
        assert response.json()["message"]


def test_upcoming_page(monkeypatch: pytest.MonkeyPatch) -> None:
    with TestClient(app) as client:
        with patch.object(
            list_upcoming_bookings,
            "asyncio_detailed",
            wraps=list_upcoming_bookings.asyncio_detailed,
        ) as sdk:
            empty = client.get("/admin/bookings")
        sdk.assert_awaited_once()
        assert "Предстоящих встреч нет" in empty.text

        assert client.post(URL, json=HOUR).status_code == 201
        page = client.get("/admin/bookings")
        assert "06.01.2026 · 10:00–11:00" in page.text
        assert "Hour" in page.text
        assert "Анна" in page.text
        assert "anna@example.org" in page.text

        monkeypatch.setenv("CALENDAR_DB", ".")
        error = client.get("/admin/bookings")
        assert "Не удалось загрузить встречи" in error.text
        assert "Предстоящих встреч нет" not in error.text


def test_overlap_across_types() -> None:
    with TestClient(app) as client:
        created = client.post(URL, json=HOUR)
        assert_contract(created, URL, 201)
        assert created.json() == {
            **HOUR,
            "meeting_type_name": "Hour",
            "end": "2026-01-06T11:00:00+03:00",
        }
        conflict = client.post(URL, json=SHORT)
        assert_contract(conflict, URL, 409)
        assert conflict.json()["code"] == "slot_taken"


def test_booking_validation() -> None:
    with TestClient(app) as client:
        for key, value in [
            ("guest_name", "  "),
            ("guest_name", "а" * 101),
            ("guest_email", "a@"),
            ("start", "2026-01-06T10:00"),
            ("start", "1767682800"),
            ("start", 1767682800),
        ]:
            response = client.post(URL, json={**HOUR, key: value})
            assert_contract(response, URL, 422)
            assert response.json()["code"] == "validation_error"
            assert response.json()["errors"][0]["field"] == key
        empty = client.post(URL, json={})
        assert_contract(empty, URL, 422)
        assert {e["field"] for e in empty.json()["errors"]} == HOUR.keys()
        utc = {**HOUR, "start": "2026-01-06T11:00:00Z", "guest_name": " Я "}
        saved = client.post(URL, json=utc)
        assert_contract(saved, URL, 201)
        assert saved.json()["guest_name"] == "Я"
        assert saved.json()["start"] == "2026-01-06T14:00:00+03:00"
        duplicate = client.post(URL, json={**HOUR, "start": saved.json()["start"]})
        assert_contract(duplicate, URL, 409)


def test_concurrent_bookings() -> None:
    ready = Barrier(2, timeout=10)

    def book(data: dict[str, str]) -> httpx2.Response:
        with TestClient(app) as client:
            ready.wait()
            return client.post(URL, json=data)

    with ThreadPoolExecutor(max_workers=2) as pool:
        first, second = sorted(
            pool.map(book, [HOUR, SHORT]), key=lambda r: r.status_code
        )
    assert_contract(first, URL, 201)
    assert_contract(second, URL, 409)
    assert second.json()["code"] == "slot_taken"
    with database() as db:
        rows = db.execute(
            "SELECT b.*, t.name AS meeting_type_name FROM bookings b "
            "JOIN meeting_types t ON t.id = b.meeting_type_id"
        )
        assert [dict(row) for row in rows] == [first.json()]
    with TestClient(app) as client:
        adjacent = "2026-01-06T11:00:00+03:00"
        slots = client.get("/api/meeting-types/short/slots")
        assert adjacent in [slot["start"] for slot in slots.json()]
        assert_contract(client.post(URL, json={**SHORT, "start": adjacent}), URL, 201)


def test_booking_refusals() -> None:
    with TestClient(app) as client:
        missing = client.post(URL, json={**HOUR, "meeting_type_id": "missing"})
        assert_contract(missing, URL, 404)
        assert missing.json()["code"] == "meeting_type_not_found"
        for start in [
            "2026-01-05T09:00",
            "2026-01-06T10:30",
            "2026-01-06T18:00",
            "2026-01-10T10:00",
            "2026-01-19T10:00",
        ]:
            denied = client.post(URL, json={**HOUR, "start": start + ":00+03:00"})
            assert_contract(denied, URL, 422)
            assert denied.json()["code"] == "invalid_slot"
        with database() as db:
            db.execute("BEGIN IMMEDIATE")
            failure = client.post(URL, json=HOUR)
            assert_contract(failure, URL, 503)
            assert failure.json()["code"] == "service_unavailable"
            assert db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0] == 0


def test_booking_form(monkeypatch: pytest.MonkeyPatch) -> None:
    url = "/meetings/hour/slots"
    with TestClient(app) as client:
        with patch.object(
            create_booking, "asyncio_detailed", wraps=create_booking.asyncio_detailed
        ) as sdk:
            invalid = client.post(url, data={**HOUR, "guest_email": "wrong"})
        sdk.assert_awaited_once()
        assert "Неверное значение" in invalid.text
        monkeypatch.setattr(
            "app.slots.calendar_now", lambda: datetime(2026, 1, 6, 10, tzinfo=MOSCOW)
        )
        late = client.post(url, data=HOUR)
        assert "Это время больше недоступно" in late.text
        assert HOUR["guest_email"] in late.text
        assert HOUR["guest_name"] in late.text
        assert "11:00" in late.text
