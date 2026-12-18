"""Доменные тесты book_room. Допишите тесты по TODO ниже."""

from datetime import datetime

import pytest

from app.models import Booking
from app.service import book_room


def at(time: str) -> datetime:
    return datetime.fromisoformat(f"2030-01-15T{time}:00")


def existing_booking(room_id: int = 1) -> Booking:
    return Booking(
        id=1,
        room_id=room_id,
        organizer="Анна",
        start_time=at("10:00"),
        end_time=at("11:00"),
    )


@pytest.mark.unit
def test_book_room_success(room, fake_rooms, fake_bookings):
    booking = book_room(
        room.id,
        "Анна",
        at("10:00"),
        at("11:00"),
        fake_rooms,
        fake_bookings,
    )

    assert fake_bookings.added == [booking]
    assert booking.room_id == room.id
    assert booking.organizer == "Анна"
    assert booking.start_time == at("10:00")
    assert booking.end_time == at("11:00")


@pytest.mark.unit
def test_book_room_missing_room(room, fake_rooms, fake_bookings):
    fake_bookings.added.append(existing_booking(room.id))
    before = fake_bookings.added.copy()

    with pytest.raises(LookupError):
        book_room(
            999, "Борис", at("12:00"), at("13:00"),
            fake_rooms, fake_bookings
        )

    assert fake_bookings.added == before


@pytest.mark.unit
@pytest.mark.parametrize(
    "start,end",
    [("10:00", "10:00"), ("11:00", "10:00")],
    ids=["zero-duration", "reversed"],
)
def test_book_room_invalid_interval(
    start, end, room, fake_rooms, fake_bookings
):
    fake_bookings.added.append(existing_booking(room.id))
    before = fake_bookings.added.copy()

    with pytest.raises(ValueError):
        book_room(
            room.id, "Борис", at(start), at(end),
            fake_rooms, fake_bookings
        )

    assert fake_bookings.added == before


@pytest.mark.unit
@pytest.mark.parametrize(
    "start,end,allowed",
    [
        ("09:00", "10:00", True),
        ("11:00", "12:00", True),
        ("09:30", "10:30", False),
        ("10:30", "11:30", False),
        ("10:00", "11:00", False),
        ("09:00", "12:00", False),
        ("10:15", "10:45", False),
        ("08:00", "09:00", True),
        ("12:00", "13:00", True),
        ("10:00", "10:30", False),
        ("10:30", "11:00", False),
    ],
)
def test_book_room_interval_boundaries(
    start, end, allowed, room, fake_rooms, fake_bookings
):
    fake_bookings.added.append(existing_booking(room.id))
    before = fake_bookings.added.copy()

    if allowed:
        booking = book_room(
            room.id, "Борис", at(start), at(end),
            fake_rooms, fake_bookings
        )

        assert fake_bookings.added == before + [booking]
        assert booking.room_id == room.id
        assert booking.start_time == at(start)
        assert booking.end_time == at(end)

    else:
        with pytest.raises(ValueError):
            book_room(
                room.id, "Борис", at(start), at(end),
                fake_rooms, fake_bookings
            )

        assert fake_bookings.added == before


@pytest.mark.unit
def test_book_room_same_time_in_another_room(
    room, fake_rooms, fake_bookings
):
    fake_bookings.added.append(existing_booking(room.id + 1))
    before = fake_bookings.added.copy()

    booking = book_room(
        room.id, "Борис", at("10:00"), at("11:00"),
        fake_rooms, fake_bookings
    )

    assert fake_bookings.added == before + [booking]
    assert booking.room_id == room.id
