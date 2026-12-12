from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.repositories.booking_repository import (
    create_booking
)
from app.repositories.event_repository import (
    get_event_for_update
)
from app.services.event_service import (
    EventNotFoundError
)


class InsufficientSeatsError(Exception):
    pass


class EventStartedError(Exception):
    pass


def book_tickets(
    db: Session,
    user_id: int,
    event_id: int,
    tickets: int
) -> Booking:

    try:
        event = get_event_for_update(
            db, event_id
        )

        if event is None:
            raise EventNotFoundError(
                "Event not found"
            )

        if event.event_datetime <= datetime.now(
            timezone.utc
        ):
            raise EventStartedError(
                "Cannot book an event that has started"
            )

        if tickets > event.seats_available:
            raise InsufficientSeatsError(
                "Not enough seats available"
            )

        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            total_price=event.ticket_price * tickets,
            status="confirmed"
        )

        event.seats_available -= tickets

        create_booking(db, booking)

        db.commit()

    except Exception:
        db.rollback()
        raise

    return booking
