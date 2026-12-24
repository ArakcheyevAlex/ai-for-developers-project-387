from datetime import datetime

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from .meeting_types import meeting_type_not_found
from .schedule import MOSCOW, Interval, free_slots
from .storage import database

router = APIRouter()


def calendar_now() -> datetime:
    return datetime.now(MOSCOW)


@router.get("/api/meeting-types/{id}/slots")
def available_slots(id: str) -> JSONResponse:
    with database() as db:
        meeting = db.execute(
            "SELECT duration_minutes FROM meeting_types WHERE id = ?", (id,)
        ).fetchone()
        if not meeting:
            return meeting_type_not_found()
        booked = [
            Interval(datetime.fromisoformat(start), datetime.fromisoformat(end))
            for start, end in db.execute("SELECT start, end FROM bookings")
        ]
    slots = free_slots(meeting["duration_minutes"], calendar_now(), booked)
    return JSONResponse(
        [
            {"start": slot.start.isoformat(), "end": slot.end.isoformat()}
            for slot in slots
        ]
    )
