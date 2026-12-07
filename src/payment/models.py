from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import DECIMAL, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from src.db.enums import OrderStatus
from src.db.models import Base


class Order(Base):
    __tablename__ = "Orders"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("Users.id"))
    status: Mapped[OrderStatus] = mapped_column(default=OrderStatus.PENDING)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    expired_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    final_sum: Mapped[Decimal] = mapped_column(DECIMAL(10, 2))
