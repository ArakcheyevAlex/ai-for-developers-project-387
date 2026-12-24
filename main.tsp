import "@typespec/http";
using TypeSpec.Http;

@service(#{ title: "Календарь звонков" })
namespace Calendar;

model MeetingType {
  id: string;
  name: string;
  description: string;
  duration_minutes: int32;
}

model ServiceUnavailable {
  code: "service_unavailable";
  message: string;
}

model FieldError {
  field: string;
  message: string;
}

model ValidationError {
  code: "validation_error";
  message: string;
  errors: FieldError[];
}

model MeetingTypeExists {
  code: "meeting_type_exists";
  message: string;
}

@route("/api/meeting-types")
@post op createMeetingType(@body item: MeetingType): {
  @statusCode status: 201;
  @body result: MeetingType;
} | {
  @statusCode status: 409;
  @body error: MeetingTypeExists;
} | {
  @statusCode status: 422;
  @body error: ValidationError;
} | {
  @statusCode status: 503;
  @body error: ServiceUnavailable;
};

@route("/api/meeting-types")
@get op listMeetingTypes(): MeetingType[] | {
  @statusCode status: 503;
  @body error: ServiceUnavailable;
};

model Slot {
  start: offsetDateTime;
  end: offsetDateTime;
}

model MeetingTypeNotFound {
  code: "meeting_type_not_found";
  message: string;
}

model BookingInput {
  meeting_type_id: string;
  start: offsetDateTime;
  guest_name: string;
  guest_email: string;
}

model Booking {
  ...BookingInput;
  meeting_type_name: string;
  end: offsetDateTime;
}

model SlotTaken {
  code: "slot_taken";
  message: string;
}

model InvalidSlot {
  code: "invalid_slot";
  message: string;
}

@route("/api/bookings")
@post op createBooking(@body item: BookingInput): {
  @statusCode status: 201;
  @body result: Booking;
} | {
  @statusCode status: 404;
  @body error: MeetingTypeNotFound;
} | {
  @statusCode status: 409;
  @body error: SlotTaken;
} | {
  @statusCode status: 422;
  @body error: ValidationError | InvalidSlot;
} | {
  @statusCode status: 503;
  @body error: ServiceUnavailable;
};

@route("/api/bookings/upcoming")
@get op listUpcomingBookings(): Booking[] | {
  @statusCode status: 503;
  @body error: ServiceUnavailable;
};

@route("/api/meeting-types/{id}/slots")
@get op listSlots(@path id: string): Slot[] | {
  @statusCode status: 404;
  @body error: MeetingTypeNotFound;
} | {
  @statusCode status: 503;
  @body error: ServiceUnavailable;
};
