from enum import StrEnum


class SlotTakenCode(StrEnum):
    SLOT_TAKEN = "slot_taken"

    def __str__(self) -> str:
        return str(self.value)
