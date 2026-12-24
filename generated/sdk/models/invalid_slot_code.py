from enum import StrEnum


class InvalidSlotCode(StrEnum):
    INVALID_SLOT = "invalid_slot"

    def __str__(self) -> str:
        return str(self.value)
