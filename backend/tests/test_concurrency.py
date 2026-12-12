from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from threading import Barrier

from sqlalchemy import select

from app.models.event import Event
from app.models.booking import Booking

from app.services.booking_service import (
    book_tickets,
    cancel_booking,
    InsufficientSeatsError,
    BookingAlreadyCancelledError
)

from tests.conftest import TestingSessionLocal


def create_test_event(db_session):
    event = Event(
        event_code="CONCURRENT001",
        name="Concurrent Booking Event",
        venue="Ahmedabad",
        category="Technology",
        event_datetime=(
            datetime.now(timezone.utc)
            + timedelta(days=10)
        ),
        ticket_price=Decimal("499.00"),
        seats_available=5
    )

    db_session.add(event)
    db_session.commit()

    return event


def test_concurrent_bookings_prevent_overselling(
    db_session, regular_user, admin_user
):
    event = create_test_event(db_session)

    event_id = event.id

    barrier = Barrier(2, timeout=10)

    def attempt_booking(user_id):
        with TestingSessionLocal() as session:
            barrier.wait()

            try:
                book_tickets(
                    session,
                    user_id,
                    event_id,
                    4
                )

                return "confirmed"

            except InsufficientSeatsError:
                return "rejected"

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(
            executor.map(
                attempt_booking,
                [regular_user.id, admin_user.id]
            )
        )

    assert results.count("confirmed") == 1
    assert results.count("rejected") == 1

    db_session.refresh(event)

    assert event.seats_available == 1

    bookings = db_session.scalars(
        select(Booking).where(
            Booking.event_id == event_id
        )
    ).all()

    assert len(bookings) == 1
    assert bookings[0].tickets == 4


def test_concurrent_cancellation_restores_seats_once(
    db_session, regular_user
):
    event = create_test_event(db_session)

    user_id = regular_user.id

    booking = book_tickets(
        db_session,
        user_id,
        event.id,
        2
    )

    booking_id = booking.id

    barrier = Barrier(2, timeout=10)

    def attempt_cancellation():
        with TestingSessionLocal() as session:
            barrier.wait()

            try:
                cancel_booking(
                    session,
                    user_id,
                    booking_id
                )

                return "cancelled"

            except BookingAlreadyCancelledError:
                return "rejected"

    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(
            attempt_cancellation
        )

        second = executor.submit(
            attempt_cancellation
        )

        results = [
            first.result(),
            second.result()
        ]

    assert results.count("cancelled") == 1
    assert results.count("rejected") == 1

    db_session.refresh(event)
    db_session.refresh(booking)

    assert event.seats_available == 5
    assert booking.status == "cancelled"