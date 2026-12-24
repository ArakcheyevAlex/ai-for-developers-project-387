"""Contains all the data models used in inputs/outputs"""

from .booking import Booking
from .booking_input import BookingInput
from .field_error import FieldError
from .invalid_slot import InvalidSlot
from .invalid_slot_code import InvalidSlotCode
from .meeting_type import MeetingType
from .meeting_type_exists import MeetingTypeExists
from .meeting_type_exists_code import MeetingTypeExistsCode
from .meeting_type_not_found import MeetingTypeNotFound
from .meeting_type_not_found_code import MeetingTypeNotFoundCode
from .service_unavailable import ServiceUnavailable
from .service_unavailable_code import ServiceUnavailableCode
from .slot import Slot
from .slot_taken import SlotTaken
from .slot_taken_code import SlotTakenCode
from .validation_error import ValidationError
from .validation_error_code import ValidationErrorCode

__all__ = (
    "Booking",
    "BookingInput",
    "FieldError",
    "InvalidSlot",
    "InvalidSlotCode",
    "MeetingType",
    "MeetingTypeExists",
    "MeetingTypeExistsCode",
    "MeetingTypeNotFound",
    "MeetingTypeNotFoundCode",
    "ServiceUnavailable",
    "ServiceUnavailableCode",
    "Slot",
    "SlotTaken",
    "SlotTakenCode",
    "ValidationError",
    "ValidationErrorCode",
)
