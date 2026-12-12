from decimal import Decimal
from typing import Annotated

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator
)


class EventDetails(BaseModel):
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


class EventCreate(EventDetails):
    seats_available: int = Field(
        ge=0,
        le=2147483647,
        strict=True
    )


class EventResponse(EventCreate):
    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


class EventSearch(BaseModel):
    name: str | None = Field(
        default=None,
        max_length=150
    )

    venue: str | None = Field(
        default=None,
        max_length=200
    )

    category: str | None = Field(
        default=None,
        max_length=100
    )

    min_price: Decimal | None = Field(
        default=None,
        ge=0
    )

    max_price: Decimal | None = Field(
        default=None,
        ge=0
    )

    start_date: AwareDatetime | None = None
    end_date: AwareDatetime | None = None

    @model_validator(mode="after")
    def validate_ranges(self):

        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError(
                "Minimum price cannot exceed maximum price"
            )

        if (
            self.start_date is not None
            and self.end_date is not None
            and self.start_date > self.end_date
        ):
            raise ValueError(
                "Start date cannot be after end date"
            )

        return self


class EventUpdate(EventDetails):
    seats_available: int | None = Field(
        default=None,
        ge=0,
        le=2147483647,
        strict=True,
        exclude=True
    )


class AddSeatsRequest(BaseModel):
    seats: int = Field(
        gt=0,
        le=2147483647,
        strict=True
    )