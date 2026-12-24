import json
import os
import subprocess
from pathlib import Path
from urllib.request import urlopen
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
SEED = """
from app.storage import database
with database() as db, db:
    db.execute(
        "INSERT INTO meeting_types (id, name, description, duration_minutes) "
        "VALUES ('intro', 'Знакомство', 'Первый звонок', 30)"
    )
    db.execute(
        "INSERT INTO bookings "
        "(meeting_type_id, start, end, guest_name, guest_email) "
        "VALUES ('intro', '2030-01-10T10:00:00+03:00', "
        "'2030-01-10T10:30:00+03:00', 'Мария', 'guest@example.org')"
    )
"""
READ = """
import json
from app.storage import database
with database() as db:
    print(json.dumps([
        [dict(row) for row in db.execute("SELECT * FROM meeting_types")],
        [dict(row) for row in db.execute("SELECT * FROM bookings")],
    ]))
"""


def test_calendar_survives_recreation() -> None:
    project = f"calendar-test-{uuid4().hex}"

    def compose(*args: str) -> str:
        return subprocess.check_output(
            ["docker", "compose", "-p", project, "-f", "compose.yaml", *args],
            cwd=ROOT,
            env={**os.environ, "CALENDAR_PORT": "0"},
            text=True,
        ).strip()

    def snapshot() -> str:
        address = compose("port", "calendar", "8000")

        def get(path: str) -> str:
            with urlopen(f"http://{address}{path}", timeout=5) as response:
                assert response.status == 200
                body: bytes = response.read()
                return body.decode()

        assert "Записаться на звонок" in get("/")
        assert "Знакомство" in get("/meetings")
        assert json.loads(get("/api/meeting-types")) == [
            {
                "id": "intro",
                "name": "Знакомство",
                "description": "Первый звонок",
                "duration_minutes": 30,
            }
        ]
        return compose("exec", "-T", "calendar", "python", "-c", READ)

    compose("build")
    try:
        compose("up", "-d", "--wait")
        original = compose("ps", "-q", "calendar")
        compose("exec", "-T", "calendar", "python", "-c", SEED)
        before = snapshot()
        types, bookings = json.loads(before)
        assert len(types) == len(bookings) == 1

        compose("restart")
        compose("up", "-d", "--wait", "--no-recreate")
        assert compose("ps", "-q", "calendar") == original
        assert snapshot() == before

        compose("up", "-d", "--wait", "--force-recreate")
        assert compose("ps", "-q", "calendar") != original
        assert snapshot() == before
    finally:
        compose("down", "--rmi", "local")
        subprocess.run(["docker", "volume", "rm", f"{project}_data"], check=True)
