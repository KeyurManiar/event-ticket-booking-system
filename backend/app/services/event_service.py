from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.repositories.event_repository import (
    create_event,
    get_event_by_code,
    find_upcoming_events,
    get_event_for_update
)
from app.repositories.booking_repository import (
    has_confirmed_bookings,
    count_confirmed_tickets
)
from app.schemas.event import (
    EventCreate,
    EventSearch,
    EventUpdate
)


MAX_EVENT_CAPACITY = 2147483647


class DuplicateEventCodeError(Exception):
    pass


class EventNotFoundError(Exception):
    pass


class SeatLimitError(Exception):
    pass


class ActiveBookingsError(Exception):
    pass


def add_event(
    db: Session,
    data: EventCreate
) -> Event:

    if get_event_by_code(db, data.event_code):
        raise DuplicateEventCodeError(
            "Event code already exists"
        )

    event = Event(**data.model_dump())

    try:
        create_event(db, event)
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise DuplicateEventCodeError(
                "Event code already exists"
            ) from exc

        raise

    return event


def list_upcoming_events(db: Session) -> list[Event]:
    return find_upcoming_events(db)


def search_events(
    db: Session,
    filters: EventSearch
) -> list[Event]:

    return find_upcoming_events(
        db,
        **filters.model_dump()
    )


def update_event(
    db: Session,
    event_id: int,
    data: EventUpdate
) -> Event:

    try:
        event = get_event_for_update(db, event_id)

        if event is None:
            raise EventNotFoundError(
                "Event not found"
            )

        existing_event = get_event_by_code(
            db, data.event_code
        )

        if (
            existing_event is not None
            and existing_event.id != event_id
        ):
            raise DuplicateEventCodeError(
                "Event code already exists"
            )

        event_details = data.model_dump(
            exclude={"seats_available"}
        )

        for field, value in event_details.items():
            setattr(event, field, value)

        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise DuplicateEventCodeError(
                "Event code already exists"
            ) from exc

        raise

    except Exception:
        db.rollback()
        raise

    db.refresh(event)

    return event


def delete_event(
    db: Session,
    event_id: int
) -> None:

    try:
        event = get_event_for_update(db, event_id)

        if event is None:
            raise EventNotFoundError(
                "Event not found"
            )

        if has_confirmed_bookings(db, event_id):
            raise ActiveBookingsError(
                "Cannot delete an event with confirmed bookings"
            )

        event.is_deleted = True

        db.commit()

    except Exception:
        db.rollback()
        raise


def add_seats(
    db: Session,
    event_id: int,
    seats: int
) -> Event:

    try:
        event = get_event_for_update(db, event_id)

        if event is None:
            raise EventNotFoundError(
                "Event not found"
            )

        confirmed_tickets = count_confirmed_tickets(
            db, event_id
        )

        new_capacity = (
            event.seats_available
            + confirmed_tickets
            + seats
        )

        if new_capacity > MAX_EVENT_CAPACITY:
            raise SeatLimitError(
                "Maximum seat limit exceeded"
            )

        event.seats_available += seats

        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(event)

    return event