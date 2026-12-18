"""Интеграционный тест book_room на реальной базе. Допишите тест по TODO ниже."""

from datetime import datetime

import pytest
from sqlalchemy import select

from app.models import Booking, Room
from app.repositories import BookingRepository, RoomRepository
from app.service import book_room


@pytest.mark.integration
def test_book_room_persists_in_database(db_session):
    room = Room(
        name="Тестовая переговорная",
        capacity=4,
    )

    db_session.add(room)
    db_session.flush()
    room_id = room.id

    start = datetime(2030, 1, 15, 10, 0)
    end = datetime(2030, 1, 15, 11, 0)

    booking = book_room(
        room_id,
        "Анна",
        start,
        end,
        RoomRepository(db_session),
        BookingRepository(db_session),
    )

    saved = db_session.execute(
        select(Booking.__table__).where(
            Booking.__table__.c.id == booking.id
        )
    ).mappings().one()

    assert saved["room_id"] == room_id
    assert saved["start_time"] == start
    assert saved["end_time"] == end
    assert saved["organizer"] == "Анна"
