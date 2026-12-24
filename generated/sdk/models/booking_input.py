from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="BookingInput")


@_attrs_define
class BookingInput:
    """
    Attributes:
        meeting_type_id (str):
        start (datetime.datetime):
        guest_name (str):
        guest_email (str):
    """

    meeting_type_id: str
    start: datetime.datetime
    guest_name: str
    guest_email: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        meeting_type_id = self.meeting_type_id

        start = self.start.isoformat()

        guest_name = self.guest_name

        guest_email = self.guest_email

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "meeting_type_id": meeting_type_id,
                "start": start,
                "guest_name": guest_name,
                "guest_email": guest_email,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        meeting_type_id = d.pop("meeting_type_id")

        start = datetime.datetime.fromisoformat(d.pop("start"))

        guest_name = d.pop("guest_name")

        guest_email = d.pop("guest_email")

        booking_input = cls(
            meeting_type_id=meeting_type_id,
            start=start,
            guest_name=guest_name,
            guest_email=guest_email,
        )

        booking_input.additional_properties = d
        return booking_input

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
