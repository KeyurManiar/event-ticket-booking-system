from decimal import Decimal
from typing import Annotated

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints
)


class EventCreate(BaseModel):
    event_code: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=50
        )
    ]

    name: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=150
        )
    ]

    venue: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=200
        )
    ]

    category: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=100
        )
    ]

    event_datetime: AwareDatetime

    ticket_price: Decimal = Field(
        ge=0,
        max_digits=10,
        decimal_places=2
    )

    seats_available: int = Field(
        ge=0,
        le=2147483647,
        strict=True
    )


class EventResponse(EventCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)