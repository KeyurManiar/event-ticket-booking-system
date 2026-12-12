from sqlalchemy.orm import Session

from app.models.booking import Booking


def create_booking(
    db: Session,
    booking: Booking
) -> Booking:

    db.add(booking)
    db.flush()
    db.refresh(booking)

    return booking