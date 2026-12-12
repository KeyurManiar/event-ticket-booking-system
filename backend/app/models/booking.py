from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Booking(Base):
    __tablename__ = "bookings"

    __table_args__ = (
        CheckConstraint(
            "tickets > 0",
            name="ck_bookings_tickets"
        ),
        CheckConstraint(
            "total_price >= 0",
            name="ck_bookings_total_price"
        ),
        CheckConstraint(
            "status IN ('confirmed', 'cancelled')",
            name="ck_bookings_status"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    event_id: Mapped[int] = mapped_column(
        ForeignKey("events.id"),
        nullable=False,
        index=True
    )

    tickets: Mapped[int] = mapped_column(
        nullable=False
    )

    total_price: Mapped[Decimal] = mapped_column(
        Numeric(20, 2),
        nullable=False
    )

    booking_datetime: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default="confirmed"
    )