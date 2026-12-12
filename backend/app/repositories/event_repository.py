from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event import Event


def get_event_by_code(
    db: Session,
    event_code: str
) -> Event | None:

    return db.scalar(
        select(Event).where(
            Event.event_code == event_code
        )
    )


def create_event(
    db: Session,
    event: Event
) -> Event:

    db.add(event)
    db.flush()
    db.refresh(event)

    return event