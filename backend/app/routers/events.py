from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Response,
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
    EventSearch,
    EventUpdate,
    AddSeatsRequest
)
from app.services.event_service import (
    DuplicateEventCodeError,
    EventNotFoundError,
    SeatLimitError,
    ActiveBookingsError,
    add_event,
    list_upcoming_events,
    search_events,
    update_event,
    delete_event,
    add_seats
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
            status_code=409,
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


@router.put(
    "/{event_id}",
    response_model=EventResponse
)
def update(
    event_id: int,
    data: EventUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    try:
        return update_event(db, event_id, data)

    except EventNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except DuplicateEventCodeError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete(
    event_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    try:
        delete_event(db, event_id)

        return Response(
            status_code=status.HTTP_204_NO_CONTENT
        )

    except EventNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except ActiveBookingsError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc


@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse
)
def increase_seats(
    event_id: int,
    data: AddSeatsRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    try:
        return add_seats(
            db, event_id, data.seats
        )

    except EventNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except SeatLimitError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc