from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.repositories.event_repository import (
    create_event,
    get_event_by_code
)
from app.schemas.event import EventCreate


class DuplicateEventCodeError(Exception):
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