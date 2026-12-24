from datetime import UTC, datetime, timedelta

from app.schedule import MOSCOW, Interval, free_slots, working_slots


def test_window_moves_at_moscow_midnight() -> None:
    midnight = datetime(2026, 1, 5, 21, tzinfo=UTC)
    before = list(working_slots(540, midnight - timedelta(seconds=1)))
    after = list(working_slots(540, midnight))
    assert [s.start.day for s in before] == [6, 7, 8, 9, 12, 13, 14, 15, 16]
    assert [s.start.day for s in after] == [6, 7, 8, 9, 12, 13, 14, 15, 16, 19]
    assert after[-1].end == datetime(2026, 1, 19, 18, tzinfo=MOSCOW)


def test_only_future_slots_fit_inside_workday() -> None:
    now = datetime(2026, 1, 5, 10, tzinfo=MOSCOW)
    assert next(working_slots(60, now)).start.hour == 11
    assert next(working_slots(17, now)).start == now.replace(minute=8)
    assert not list(working_slots(541, now))
    assert not list(working_slots(1440, now))
    assert next(working_slots(540, now)).start == now.replace(day=6, hour=9)


def test_overlaps_do_not_shift_the_grid() -> None:
    now = datetime(2026, 1, 5, 8, tzinfo=MOSCOW)
    busy = Interval(now.replace(hour=9, minute=45), now.replace(hour=10, minute=30))
    assert [s.start.strftime("%H:%M") for s in list(working_slots(45, now))[:3]] == [
        "09:00",
        "09:45",
        "10:30",
    ]
    free = list(free_slots(45, now, [busy]))
    assert [s.start.strftime("%H:%M") for s in free[:2]] == ["09:00", "10:30"]
    assert next(free_slots(60, now, [busy])).start.hour == 11
