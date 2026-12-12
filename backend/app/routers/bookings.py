from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    status
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.booking import (
    BookingCreate,
    BookingResponse,
    BookingHistoryResponse
)
from app.services.booking_service import (
    book_tickets,
    list_my_bookings,
    cancel_booking,
    InsufficientSeatsError,
    EventStartedError,
    BookingNotFoundError,
    BookingOwnershipError,
    BookingAlreadyCancelledError
)
from app.services.event_service import (
    EventNotFoundError,
    SeatLimitError
)


router = APIRouter(
    prefix="/api",
    tags=["Bookings"]
)


@router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED
)
def book(
    event_id: Annotated[
        int, Path(ge=1, le=2147483647)
    ],
    data: BookingCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    try:
        return book_tickets(
            db,
            user.id,
            event_id,
            data.tickets
        )

    except EventNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except (
        InsufficientSeatsError,
        EventStartedError
    ) as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc


@router.get(
    "/bookings/me",
    response_model=list[BookingHistoryResponse]
)
def my_bookings(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return list_my_bookings(
        db, user.id
    )


@router.post(
    "/bookings/{booking_id}/cancel",
    response_model=BookingResponse
)
def cancel(
    booking_id: Annotated[
        int, Path(ge=1, le=2147483647)
    ],
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    try:
        return cancel_booking(
            db,
            user.id,
            booking_id
        )

    except (
        BookingNotFoundError,
        EventNotFoundError
    ) as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except BookingOwnershipError as exc:
        raise HTTPException(
            status_code=403,
            detail=str(exc)
        ) from exc

    except (
        BookingAlreadyCancelledError,
        EventStartedError,
        SeatLimitError
    ) as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc