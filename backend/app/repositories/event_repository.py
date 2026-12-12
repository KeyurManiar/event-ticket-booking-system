from datetime import datetime, timezone
from decimal import Decimal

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


def find_upcoming_events(
    db: Session,
    *,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None
) -> list[Event]:

    query = select(Event).where(
        Event.event_datetime > datetime.now(timezone.utc),
        Event.is_deleted.is_(False)
    )

    if name:
        query = query.where(
            Event.name.icontains(name, autoescape=True)
        )

    if venue:
        query = query.where(
            Event.venue.icontains(venue, autoescape=True)
        )

    if category:
        query = query.where(
            Event.category.icontains(
                category, autoescape=True
            )
        )

    if min_price is not None:
        query = query.where(
            Event.ticket_price >= min_price
        )

    if max_price is not None:
        query = query.where(
            Event.ticket_price <= max_price
        )

    if start_date is not None:
        query = query.where(
            Event.event_datetime >= start_date
        )

    if end_date is not None:
        query = query.where(
            Event.event_datetime <= end_date
        )

    query = query.order_by(
        Event.event_datetime.asc(),
        Event.id.asc()
    )

    return list(db.scalars(query).all())


def get_event_for_update(
    db: Session,
    event_id: int
) -> Event | None:

    query = select(Event).where(
        Event.id == event_id,
        Event.is_deleted.is_(False)
    ).with_for_update()

    return db.scalar(
        query.execution_options(
            populate_existing=True
        )
    )