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
    BookingResponse
)
from app.services.booking_service import (
    book_tickets,
    InsufficientSeatsError,
    EventStartedError
)
from app.services.event_service import (
    EventNotFoundError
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