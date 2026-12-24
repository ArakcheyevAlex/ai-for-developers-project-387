from enum import StrEnum


class MeetingTypeNotFoundCode(StrEnum):
    MEETING_TYPE_NOT_FOUND = "meeting_type_not_found"

    def __str__(self) -> str:
        return str(self.value)
