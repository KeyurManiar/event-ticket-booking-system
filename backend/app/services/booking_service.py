from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.repositories.booking_repository import (
    create_booking,
    find_user_bookings,
    get_booking_by_id,
    get_booking_for_update
)
from app.repositories.event_repository import (
    get_event_for_update
)
from app.schemas.booking import BookingHistoryResponse
from app.services.event_service import (
    EventNotFoundError,
    SeatLimitError
)


class InsufficientSeatsError(Exception):
    pass


class EventStartedError(Exception):
    pass


class BookingNotFoundError(Exception):
    pass


class BookingOwnershipError(Exception):
    pass


class BookingAlreadyCancelledError(Exception):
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


def list_my_bookings(
    db: Session,
    user_id: int
) -> list[BookingHistoryResponse]:

    records = find_user_bookings(
        db, user_id
    )

    now = datetime.now(timezone.utc)

    return [
        BookingHistoryResponse(
            **BookingResponseData(booking),
            event_name=event.name,
            event_datetime=event.event_datetime,
            event_venue=event.venue,
            event_code=event.event_code,
            can_cancel=(
                booking.status == "confirmed"
                and event.event_datetime > now
                and not event.is_deleted
            )
        )
        for booking, event in records
    ]


def BookingResponseData(booking: Booking) -> dict:

    return {
        "id": booking.id,
        "user_id": booking.user_id,
        "event_id": booking.event_id,
        "tickets": booking.tickets,
        "total_price": booking.total_price,
        "booking_datetime": booking.booking_datetime,
        "status": booking.status
    }


def cancel_booking(
    db: Session,
    user_id: int,
    booking_id: int
) -> Booking:

    try:
        booking = get_booking_by_id(
            db, booking_id
        )

        if booking is None:
            raise BookingNotFoundError(
                "Booking not found"
            )

        if booking.user_id != user_id:
            raise BookingOwnershipError(
                "You cannot cancel another user's booking"
            )

        event = get_event_for_update(
            db, booking.event_id
        )

        booking = get_booking_for_update(
            db, booking_id
        )

        if booking is None:
            raise BookingNotFoundError(
                "Booking not found"
            )

        if booking.status == "cancelled":
            raise BookingAlreadyCancelledError(
                "Booking is already cancelled"
            )

        if event is None:
            raise EventNotFoundError(
                "Event not found"
            )

        if event.event_datetime <= datetime.now(
            timezone.utc
        ):
            raise EventStartedError(
                "Cannot cancel after the event has started"
            )

        if (
            event.seats_available + booking.tickets
            > 2147483647
        ):
            raise SeatLimitError(
                "Maximum seat limit exceeded"
            )

        event.seats_available += booking.tickets

        booking.status = "cancelled"

        db.commit()

    except Exception:
        db.rollback()
        raise

    return booking