from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import DECIMAL, CheckConstraint, ForeignKey, String, column, func
from sqlalchemy.dialects.postgresql import ExcludeConstraint
from sqlalchemy.orm import Mapped, mapped_column

from src.db.enums import TicketStatus
from src.db.models import Base


class Ticket(Base):
    __tablename__ = "Tickets"
    __table_args__ = (
        ExcludeConstraint(
            ("seat_id", "="),
            (func.int4range(column("from_stop_order"), column("to_stop_order")), "&&"),
            using="gist",
            name="booking_no_overlap",
            where=column("status").in_(("PENDING", "PAID")),
        ),
        CheckConstraint("to_stop_order > from_stop_order", name="ck_ticket_stop_order"),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    order_id: Mapped[UUID] = mapped_column(ForeignKey("Orders.id"))
    first_name: Mapped[str] = mapped_column(String(255))
    last_name: Mapped[str] = mapped_column(String(255))
    seat_id: Mapped[int] = mapped_column(ForeignKey("Seats.id"))
    ticket_num: Mapped[str] = mapped_column(String(255), unique=True)
    price: Mapped[Decimal] = mapped_column(DECIMAL(10, 2))
    status: Mapped[TicketStatus]
    from_order_id: Mapped[int] = mapped_column(ForeignKey("TrainStops.id"))
    to_order_id: Mapped[int] = mapped_column(ForeignKey("TrainStops.id"))

    from_stop_order: Mapped[int]
    to_stop_order: Mapped[int]
