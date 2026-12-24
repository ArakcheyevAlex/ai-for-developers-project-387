from collections.abc import AsyncIterator, Awaitable
from contextlib import asynccontextmanager

import httpx2
from fastapi import Request

from generated.sdk import Client
from generated.sdk.models import MeetingTypeNotFound, ServiceUnavailable
from generated.sdk.types import Response

SDK_ERRORS = (httpx2.HTTPError, ValueError, KeyError, TypeError, AttributeError)


type ListResponse[T] = (
    Response[ServiceUnavailable | list[T]]
    | Response[MeetingTypeNotFound | ServiceUnavailable | list[T]]
)


async def read_list[T](operation: Awaitable[ListResponse[T]]) -> list[T] | None:
    try:
        result = await operation
    except SDK_ERRORS:
        return None
    # SDK принимает пустой объект за пустой список при переборе JSON.
    if result.status_code != 200 or not result.content.lstrip().startswith(b"["):
        return None
    return result.parsed if isinstance(result.parsed, list) else None


@asynccontextmanager
async def api_client(request: Request) -> AsyncIterator[Client]:
    base = "http://calendar"
    transport = httpx2.ASGITransport(app=request.app, raise_app_exceptions=False)
    async with httpx2.AsyncClient(transport=transport, base_url=base) as http:
        yield Client(base_url=base).set_async_httpx_client(http)
