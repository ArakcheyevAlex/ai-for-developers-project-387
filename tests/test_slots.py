from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schedule import MOSCOW
from app.storage import database
from generated.sdk.api.default import list_slots

from .contract import assert_contract
from .test_app import link_to

ROUTE = "/api/meeting-types/{id}/slots"


@pytest.fixture(autouse=True)
def fixed_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "app.slots.calendar_now", lambda: datetime(2026, 1, 5, 9, tzinfo=MOSCOW)
    )


def test_guest_selects_free_time() -> None:
    with database() as db, db:
        db.execute(
            "INSERT INTO meeting_types (id, name, description, duration_minutes) "
            "VALUES ('intro', 'Знакомство', 'О проекте', 45)"
        )
    with TestClient(app) as client:
        response = client.get(ROUTE.format(id="intro"))
        assert_contract(response, ROUTE, 200)
        first = response.json()[0]
        assert first == {
            "start": "2026-01-05T09:45:00+03:00",
            "end": "2026-01-05T10:30:00+03:00",
        }
        catalog = client.get("/meetings")
        with patch.object(
            list_slots, "asyncio_detailed", wraps=list_slots.asyncio_detailed
        ) as sdk:
            page = client.get(link_to(catalog.text, "Выбрать время"))
        sdk.assert_awaited_once()
        assert "Время московское (UTC+3)" in page.text
        chosen = client.get(link_to(page.text, first["start"][11:16]))
        assert "Знакомство" in chosen.text
        day = datetime.fromisoformat(first["start"]).strftime("%d.%m.%Y")
        assert day in chosen.text
        assert first["start"][11:16] + "–" + first["end"][11:16] in chosen.text
        assert first in client.get(ROUTE.format(id="intro")).json()
        with patch.object(list_slots, "asyncio_detailed") as malformed:
            malformed.return_value.status_code = 200
            malformed.return_value.content = b"{}"
            malformed.return_value.parsed = []
            html = client.get("/meetings/intro/slots").text
            assert "Не удалось загрузить расписание" in html


def test_other_meeting_blocks_time_but_not_adjacent_slot() -> None:
    with database() as db, db:
        db.executemany(
            "INSERT INTO meeting_types (id, name, description, duration_minutes) "
            "VALUES (?, 'Встреча', 'Описание', ?)",
            [("hour", 60), ("short", 30), ("long", 541)],
        )
    with TestClient(app) as client:
        url = ROUTE.format(id="short")
        start = "2026-01-06T10:00:00+03:00"
        end = "2026-01-06T11:00:00+03:00"
        assert start in [s["start"] for s in client.get(url).json()]
        with database() as db, db:
            db.execute(
                "INSERT INTO bookings VALUES ('hour', ?, ?, 'Гость', 'a@example.org')",
                (start, end),
            )
        response = client.get(url)
        assert_contract(response, ROUTE, 200)
        times = [s["start"] for s in response.json()]
        assert times == sorted(times)
        assert start not in times
        assert start.replace("10:00", "10:30") not in times
        assert end in times
        empty = client.get(ROUTE.format(id="long"))
        assert_contract(empty, ROUTE, 200)
        assert empty.json() == []


def test_slot_errors(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    with TestClient(app) as client:
        url = ROUTE.format(id="unknown")
        missing = client.get(url)
        assert_contract(missing, ROUTE, 404)
        assert missing.json()["code"] == "meeting_type_not_found"
        monkeypatch.setenv("CALENDAR_DB", str(tmp_path))
        failure = client.get(url)
        assert_contract(failure, ROUTE, 503)
        assert failure.json()["code"] == "service_unavailable"
