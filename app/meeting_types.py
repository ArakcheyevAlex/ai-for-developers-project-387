import sqlite3

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from .storage import database

router = APIRouter()


def meeting_type_not_found() -> JSONResponse:
    return JSONResponse(
        {"code": "meeting_type_not_found", "message": "Тип встречи не найден"},
        status_code=404,
    )


class MeetingTypeInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, strict=True)

    id: str = Field(pattern=r"^[a-z0-9-]{1,64}$")
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=1000)
    duration_minutes: int = Field(ge=1, le=1440)


@router.post("/api/meeting-types", status_code=201)
def create_meeting_type(item: MeetingTypeInput) -> JSONResponse:
    data = item.model_dump()
    try:
        with database() as connection, connection:
            connection.execute(
                "INSERT INTO meeting_types (id, name, description, duration_minutes) "
                "VALUES (:id, :name, :description, :duration_minutes)",
                data,
            )
    except sqlite3.IntegrityError:
        return JSONResponse(
            {"code": "meeting_type_exists", "message": "Идентификатор уже занят"},
            status_code=409,
        )
    return JSONResponse(data, status_code=201)
