from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.event import Event


def create_booking(
    db: Session,
    booking: Booking
) -> Booking:

    db.add(booking)
    db.flush()
    db.refresh(booking)

    return booking


def find_user_bookings(
    db: Session,
    user_id: int
):

    query = (
        select(Booking, Event)
        .join(Event, Booking.event_id == Event.id)
        .where(Booking.user_id == user_id)
        .order_by(
            Booking.booking_datetime.desc(),
            Booking.id.desc()
        )
    )

    return db.execute(query).all()


def get_booking_by_id(
    db: Session,
    booking_id: int
) -> Booking | None:

    return db.scalar(
        select(Booking)
        .where(Booking.id == booking_id)
        .execution_options(populate_existing=True)
    )


def get_booking_for_update(
    db: Session,
    booking_id: int
) -> Booking | None:

    query = (
        select(Booking)
        .where(Booking.id == booking_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    return db.scalar(query)


def has_confirmed_bookings(
    db: Session,
    event_id: int
) -> bool:

    query = select(Booking.id).where(
        Booking.event_id == event_id,
        Booking.status == "confirmed"
    ).limit(1)

    return db.scalar(query) is not None


def count_confirmed_tickets(
    db: Session,
    event_id: int
) -> int:

    query = select(
        func.coalesce(
            func.sum(Booking.tickets),
            0
        )
    ).where(
        Booking.event_id == event_id,
        Booking.status == "confirmed"
    )

    return int(db.scalar(query))