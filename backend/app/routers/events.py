from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import (
    get_current_user,
    require_admin
)
from app.models.user import User
from app.schemas.event import (
    EventCreate,
    EventResponse,
    EventSearch
)
from app.services.event_service import (
    DuplicateEventCodeError,
    add_event,
    list_upcoming_events,
    search_events
)


router = APIRouter(
    prefix="/api/events",
    tags=["Events"]
)


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED
)
def create_event(
    data: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    try:
        return add_event(db, data)

    except DuplicateEventCodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc)
        ) from exc


@router.get(
    "",
    response_model=list[EventResponse]
)
def get_events(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return list_upcoming_events(db)


@router.get(
    "/search",
    response_model=list[EventResponse]
)
def search(
    filters: Annotated[EventSearch, Query()],
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return search_events(db, filters)