from enum import StrEnum


class MeetingTypeExistsCode(StrEnum):
    MEETING_TYPE_EXISTS = "meeting_type_exists"

    def __str__(self) -> str:
        return str(self.value)
