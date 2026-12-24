from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

MOSCOW = ZoneInfo("Europe/Moscow")


@dataclass(frozen=True)
class Interval:
    start: datetime
    end: datetime

    def overlaps(self, other: Interval) -> bool:
        return self.start < other.end and other.start < self.end


def working_slots(minutes: int, now: datetime) -> Iterator[Interval]:
    today = now.astimezone(MOSCOW).date()
    step = timedelta(minutes=minutes)
    if step <= timedelta():
        raise ValueError("Длительность должна быть положительной")
    for offset in range(14):
        day = today + timedelta(days=offset)
        if day.weekday() >= 5:
            continue
        start = datetime.combine(day, time(9), MOSCOW)
        closing = datetime.combine(day, time(18), MOSCOW)
        while start + step <= closing:
            if start > now:
                yield Interval(start, start + step)
            start += step


def free_slots(
    minutes: int, now: datetime, bookings: Iterable[Interval]
) -> Iterator[Interval]:
    ordered = iter(sorted(bookings, key=lambda item: item.start))
    busy = next(ordered, None)
    for slot in working_slots(minutes, now):
        while busy and busy.end <= slot.start:
            busy = next(ordered, None)
        if not busy or not slot.overlaps(busy):
            yield slot
