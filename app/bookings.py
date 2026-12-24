from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
)

from . import slots
from .meeting_types import meeting_type_not_found
from .schedule import working_slots
from .storage import database

router = APIRouter()


class BookingInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    meeting_type_id: str = Field(min_length=1)
    start: AwareDatetime
    guest_name: str = Field(min_length=1, max_length=100)
    guest_email: EmailStr

    @field_validator("start", mode="before")
    @classmethod
    def require_iso_datetime(cls, value: object) -> str:
        if not isinstance(value, str) or "T" not in value.upper():
            raise ValueError("Укажите дату и время со смещением")
        return value


@router.get("/api/bookings/upcoming")
def upcoming_bookings() -> JSONResponse:
    with database() as db:
        rows = db.execute(
            "SELECT meeting_type_id, name AS meeting_type_name, start, end, "
            "guest_name, guest_email FROM bookings "
            "JOIN meeting_types ON meeting_types.id = bookings.meeting_type_id "
            "WHERE start > ? ORDER BY start",
            (slots.calendar_now().isoformat(),),
        )
        return JSONResponse([dict(row) for row in rows])


@router.post("/api/bookings", status_code=201)
def create_booking(item: BookingInput) -> JSONResponse:
    with database() as db, db:
        db.execute("BEGIN IMMEDIATE")
        meeting = db.execute(
            "SELECT name, duration_minutes FROM meeting_types WHERE id = ?",
            (item.meeting_type_id,),
        ).fetchone()
        if not meeting:
            return meeting_type_not_found()
        candidates = working_slots(meeting["duration_minutes"], slots.calendar_now())
        slot = next((s for s in candidates if s.start == item.start), None)
        if not slot:
            return JSONResponse(
                {"code": "invalid_slot", "message": "Это время больше недоступно"},
                status_code=422,
            )
        start, end = slot.start.isoformat(), slot.end.isoformat()
        if db.execute(
            "SELECT 1 FROM bookings WHERE start < ? AND end > ? LIMIT 1",
            (end, start),
        ).fetchone():
            return JSONResponse(
                {"code": "slot_taken", "message": "Это время уже занято"},
                status_code=409,
            )
        db.execute(
            "INSERT INTO bookings "
            "(meeting_type_id, start, end, guest_name, guest_email) "
            "VALUES (?, ?, ?, ?, ?)",
            (item.meeting_type_id, start, end, item.guest_name, item.guest_email),
        )
    return JSONResponse(
        {
            **item.model_dump(),
            "start": start,
            "end": end,
            "meeting_type_name": meeting["name"],
        },
        status_code=201,
    )
