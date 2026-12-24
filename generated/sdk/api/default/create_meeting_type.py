from http import HTTPStatus
from typing import Any

import httpx2

from generated.sdk import errors
from generated.sdk.client import AuthenticatedClient, Client
from generated.sdk.models.meeting_type import MeetingType
from generated.sdk.models.meeting_type_exists import MeetingTypeExists
from generated.sdk.models.service_unavailable import ServiceUnavailable
from generated.sdk.models.validation_error import ValidationError
from generated.sdk.types import Response


def _get_kwargs(
    *,
    body: MeetingType,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/meeting-types",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> MeetingType | MeetingTypeExists | ServiceUnavailable | ValidationError | None:
    if response.status_code == 201:
        response_201 = MeetingType.from_dict(response.json())

        return response_201

    if response.status_code == 409:
        response_409 = MeetingTypeExists.from_dict(response.json())

        return response_409

    if response.status_code == 422:
        response_422 = ValidationError.from_dict(response.json())

        return response_422

    if response.status_code == 503:
        response_503 = ServiceUnavailable.from_dict(response.json())

        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[MeetingType | MeetingTypeExists | ServiceUnavailable | ValidationError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: MeetingType,
) -> Response[MeetingType | MeetingTypeExists | ServiceUnavailable | ValidationError]:
    """
    Args:
        body (MeetingType):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[MeetingType | MeetingTypeExists | ServiceUnavailable | ValidationError]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    body: MeetingType,
) -> MeetingType | MeetingTypeExists | ServiceUnavailable | ValidationError | None:
    """
    Args:
        body (MeetingType):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        MeetingType | MeetingTypeExists | ServiceUnavailable | ValidationError
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: MeetingType,
) -> Response[MeetingType | MeetingTypeExists | ServiceUnavailable | ValidationError]:
    """
    Args:
        body (MeetingType):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[MeetingType | MeetingTypeExists | ServiceUnavailable | ValidationError]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: MeetingType,
) -> MeetingType | MeetingTypeExists | ServiceUnavailable | ValidationError | None:
    """
    Args:
        body (MeetingType):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        MeetingType | MeetingTypeExists | ServiceUnavailable | ValidationError
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
