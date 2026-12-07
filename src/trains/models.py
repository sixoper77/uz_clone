from datetime import datetime
from decimal import Decimal

from sqlalchemy import DECIMAL, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from src.db.enums import VagonType
from src.db.models import Base


class Train(Base):
    __tablename__ = "Trains"
    id: Mapped[int] = mapped_column(primary_key=True)
    journey_num: Mapped[str] = mapped_column(String(4))


class Vagon(Base):
    __tablename__ = "Vagons"
    __table_args__ = (
        UniqueConstraint("train_id", "vagon_num", name="uq_check_train_num"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    train_id: Mapped[int] = mapped_column(ForeignKey("Trains.id"))
    vagon_num: Mapped[int]
    vagon_type: Mapped[VagonType]
    count_places: Mapped[int]


class Station(Base):
    __tablename__ = "Stations"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True)


class TrainStop(Base):
    __tablename__ = "TrainStops"
    __table_args__ = (
        UniqueConstraint("train_id", "stop_order", name="uq_train_stop_order"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    train_id: Mapped[int] = mapped_column(ForeignKey("Trains.id"))
    station_id: Mapped[int] = mapped_column(ForeignKey("Stations.id"))
    stop_order: Mapped[int]
    departure_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    arrive_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Seat(Base):
    __tablename__ = "Seats"
    __table_args__ = (
        UniqueConstraint("vagon_id", "seat_num", name="uq_seat_vagon_num"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    vagon_id: Mapped[int] = mapped_column(ForeignKey("Vagons.id"))
    price: Mapped[Decimal] = mapped_column(DECIMAL(10, 2))
    seat_num: Mapped[int]
