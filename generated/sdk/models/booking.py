from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="Booking")


@_attrs_define
class Booking:
    """
    Attributes:
        meeting_type_id (str):
        start (datetime.datetime):
        guest_name (str):
        guest_email (str):
        meeting_type_name (str):
        end (datetime.datetime):
    """

    meeting_type_id: str
    start: datetime.datetime
    guest_name: str
    guest_email: str
    meeting_type_name: str
    end: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        meeting_type_id = self.meeting_type_id

        start = self.start.isoformat()

        guest_name = self.guest_name

        guest_email = self.guest_email

        meeting_type_name = self.meeting_type_name

        end = self.end.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "meeting_type_id": meeting_type_id,
                "start": start,
                "guest_name": guest_name,
                "guest_email": guest_email,
                "meeting_type_name": meeting_type_name,
                "end": end,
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

        meeting_type_name = d.pop("meeting_type_name")

        end = datetime.datetime.fromisoformat(d.pop("end"))

        booking = cls(
            meeting_type_id=meeting_type_id,
            start=start,
            guest_name=guest_name,
            guest_email=guest_email,
            meeting_type_name=meeting_type_name,
            end=end,
        )

        booking.additional_properties = d
        return booking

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
