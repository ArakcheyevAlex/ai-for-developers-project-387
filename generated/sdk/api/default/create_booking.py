from http import HTTPStatus
from typing import Any

import httpx2

from generated.sdk import errors
from generated.sdk.client import AuthenticatedClient, Client
from generated.sdk.models.booking import Booking
from generated.sdk.models.booking_input import BookingInput
from generated.sdk.models.invalid_slot import InvalidSlot
from generated.sdk.models.meeting_type_not_found import MeetingTypeNotFound
from generated.sdk.models.service_unavailable import ServiceUnavailable
from generated.sdk.models.slot_taken import SlotTaken
from generated.sdk.models.validation_error import ValidationError
from generated.sdk.types import Response


def _get_kwargs(
    *,
    body: BookingInput,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/api/bookings",
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> (
    Booking
    | InvalidSlot
    | ValidationError
    | MeetingTypeNotFound
    | ServiceUnavailable
    | SlotTaken
    | None
):
    if response.status_code == 201:
        response_201 = Booking.from_dict(response.json())

        return response_201

    if response.status_code == 404:
        response_404 = MeetingTypeNotFound.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = SlotTaken.from_dict(response.json())

        return response_409

    if response.status_code == 422:

        def _parse_response_422(data: object) -> InvalidSlot | ValidationError:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                response_422_type_0 = ValidationError.from_dict(data)

                return response_422_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, dict):
                raise TypeError()
            response_422_type_1 = InvalidSlot.from_dict(data)

            return response_422_type_1

        response_422 = _parse_response_422(response.json())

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
) -> Response[
    Booking
    | InvalidSlot
    | ValidationError
    | MeetingTypeNotFound
    | ServiceUnavailable
    | SlotTaken
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: BookingInput,
) -> Response[
    Booking
    | InvalidSlot
    | ValidationError
    | MeetingTypeNotFound
    | ServiceUnavailable
    | SlotTaken
]:
    """
    Args:
        body (BookingInput):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Booking | InvalidSlot | ValidationError | MeetingTypeNotFound | ServiceUnavailable | SlotTaken]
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
    body: BookingInput,
) -> (
    Booking
    | InvalidSlot
    | ValidationError
    | MeetingTypeNotFound
    | ServiceUnavailable
    | SlotTaken
    | None
):
    """
    Args:
        body (BookingInput):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Booking | InvalidSlot | ValidationError | MeetingTypeNotFound | ServiceUnavailable | SlotTaken
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    body: BookingInput,
) -> Response[
    Booking
    | InvalidSlot
    | ValidationError
    | MeetingTypeNotFound
    | ServiceUnavailable
    | SlotTaken
]:
    """
    Args:
        body (BookingInput):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Booking | InvalidSlot | ValidationError | MeetingTypeNotFound | ServiceUnavailable | SlotTaken]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    body: BookingInput,
) -> (
    Booking
    | InvalidSlot
    | ValidationError
    | MeetingTypeNotFound
    | ServiceUnavailable
    | SlotTaken
    | None
):
    """
    Args:
        body (BookingInput):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Booking | InvalidSlot | ValidationError | MeetingTypeNotFound | ServiceUnavailable | SlotTaken
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
