from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class BookingCreate(BaseModel):
    tickets: int = Field(
        gt=0,
        le=2147483647,
        strict=True
    )


class BookingResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: Decimal
    booking_datetime: datetime
    status: str

    model_config = ConfigDict(
        from_attributes=True
    )


class BookingHistoryResponse(BookingResponse):
    event_name: str
    event_datetime: datetime
    event_venue: str
    event_code: str
    can_cancel: bool