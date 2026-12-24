FROM python:3.14-slim-trixie

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
WORKDIR /calendar
COPY pyproject.toml uv.lock ./
RUN python -c "from zoneinfo import ZoneInfo; ZoneInfo('Europe/Moscow')" \
    && uv sync --locked --no-dev --no-cache \
    && install -d -o 10001 -g 10001 /data

COPY app app
COPY generated/sdk generated/sdk
ENV PATH="/calendar/.venv/bin:$PATH" CALENDAR_DB=/data/calendar.db
USER 10001:10001
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port \"${PORT:-8000}\""]
