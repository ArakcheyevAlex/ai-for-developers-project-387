import sqlite3
from datetime import date, datetime
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import (
    HTMLResponse,
    JSONResponse,
    PlainTextResponse,
    RedirectResponse,
    Response,
)
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from generated.sdk.api.default import (
    create_booking,
    create_meeting_type,
    list_meeting_types,
    list_slots,
    list_upcoming_bookings,
)
from generated.sdk.models import (
    Booking,
    BookingInput,
    InvalidSlot,
    MeetingTypeExists,
    ServiceUnavailable,
    SlotTaken,
    ValidationError,
)
from generated.sdk.models.meeting_type import MeetingType
from generated.sdk.models.slot import Slot

from . import bookings, meeting_types
from .client import SDK_ERRORS, api_client, read_list
from .slots import router as slots_router
from .storage import database

app = FastAPI(title="Календарь звонков")
app.include_router(meeting_types.router)
app.include_router(slots_router)
app.include_router(bookings.router)
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"))
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


@app.exception_handler(RequestValidationError)
async def invalid_request(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = []
    for error in exc.errors():
        location = error["loc"]
        field = str(location[1]) if len(location) > 1 else "body"
        message = "Неверное значение"
        if error["type"] == "missing":
            message = "Обязательное поле"
        errors.append({"field": field, "message": message})
    return JSONResponse(
        {"code": "validation_error", "message": "Проверьте поля", "errors": errors},
        status_code=422,
    )


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request=request, name="index.html")


@app.exception_handler(sqlite3.Error)
async def unavailable(request: Request, exc: sqlite3.Error) -> JSONResponse:
    return JSONResponse(
        {"code": "service_unavailable", "message": "Хранилище недоступно"},
        status_code=503,
    )


@app.get("/api/meeting-types")
def catalog() -> JSONResponse:
    with database() as connection:
        rows = connection.execute(
            "SELECT id, name, description, duration_minutes "
            "FROM meeting_types ORDER BY sequence"
        )
        return JSONResponse([dict(row) for row in rows])


async def load_catalog(request: Request) -> list[MeetingType] | None:
    async with api_client(request) as client:
        return await read_list(list_meeting_types.asyncio_detailed(client=client))


@app.get("/meetings", response_class=HTMLResponse, include_in_schema=False)
async def meetings(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="meetings.html",
        context={"items": await load_catalog(request)},
    )


@app.get("/admin/bookings", response_class=HTMLResponse, include_in_schema=False)
async def admin_bookings(request: Request) -> HTMLResponse:
    async with api_client(request) as client:
        items = await read_list(list_upcoming_bookings.asyncio_detailed(client=client))
    return templates.TemplateResponse(
        request=request, name="admin_bookings.html", context={"items": items}
    )


@app.api_route("/admin/meetings", methods=["GET", "POST"], include_in_schema=False)
async def admin_meetings(request: Request) -> Response:
    values: dict[str, str] = {}
    errors: dict[str, str] = {}
    message = ""
    if request.method == "POST":
        async with request.form() as form:
            keys = ("id", "name", "description", "duration_minutes")
            values = {key: str(form.get(key, "")) for key in keys}
        duration = values["duration_minutes"].strip().lstrip("0")
        item = MeetingType(
            id=values["id"],
            name=values["name"],
            description=values["description"],
            duration_minutes=(
                int(duration) if duration.isdecimal() and len(duration) <= 4 else 0
            ),
        )
        message = "Не удалось создать тип встречи"
        try:
            async with api_client(request) as client:
                result = await create_meeting_type.asyncio_detailed(
                    client=client, body=item
                )
        except SDK_ERRORS:
            pass
        else:
            body = result.parsed
            if isinstance(body, MeetingType):
                return RedirectResponse("/admin/meetings", status_code=303)
            if isinstance(
                body, (MeetingTypeExists, ServiceUnavailable, ValidationError)
            ):
                message = body.message
            if isinstance(body, ValidationError):
                errors = {e.field: e.message for e in body.errors}
    return templates.TemplateResponse(
        request=request,
        name="admin_meetings.html",
        context={
            "items": await load_catalog(request),
            "values": values,
            "message": message,
            "errors": errors,
        },
    )


@app.get("/meetings/{id}/slots", response_class=HTMLResponse, include_in_schema=False)
async def slots(request: Request, id: str, start: str | None = None) -> HTMLResponse:
    return await render_slots(request, id, start)


@app.post("/meetings/{id}/slots", include_in_schema=False)
async def confirm(request: Request, id: str) -> HTMLResponse:
    async with request.form() as form:
        values = {k: str(form.get(k, "")) for k in ("guest_name", "guest_email")}
        if "select_time" in form:
            return await render_slots(request, id, str(form["select_time"]), values)
        start = str(form.get("start", ""))
    message = "Не удалось подтвердить запись"
    errors = {}
    try:
        item = BookingInput(
            meeting_type_id=id, start=datetime.fromisoformat(start), **values
        )
        async with api_client(request) as client:
            result = await create_booking.asyncio_detailed(client=client, body=item)
    except SDK_ERRORS:
        pass
    else:
        body = result.parsed
        if isinstance(body, Booking):
            return templates.TemplateResponse(
                request=request, name="confirmed.html", context={"booking": body}
            )
        if isinstance(body, (SlotTaken, InvalidSlot)):
            return await render_slots(request, id, None, values, body.message)
        if isinstance(body, ValidationError):
            message = body.message
            errors = {e.field: e.message for e in body.errors}
    return await render_slots(request, id, start, values, message, errors)


async def render_slots(
    request: Request,
    id: str,
    start: str | None,
    values: dict[str, str] | None = None,
    message: str = "",
    errors: dict[str, str] | None = None,
) -> HTMLResponse:
    items = await load_catalog(request)
    meeting = next((item for item in items or [] if item.id == id), None)
    available = None
    if meeting:
        async with api_client(request) as client:
            available = await read_list(list_slots.asyncio_detailed(id, client=client))
    chosen = next((s for s in available or [] if s.start.isoformat() == start), None)
    days: dict[date, list[Slot]] = {}
    for slot in available or []:
        days.setdefault(slot.start.date(), []).append(slot)
    return templates.TemplateResponse(
        request=request,
        name="slots.html",
        context={
            "meeting": meeting,
            "available": available,
            "days": days,
            "chosen": chosen,
            "requested": start,
            "values": values,
            "message": message,
            "errors": errors or {},
            "missing": items is not None and meeting is None,
        },
    )


@app.get("/status", response_class=PlainTextResponse, include_in_schema=False)
async def status() -> str:
    return "Сервер доступен"
