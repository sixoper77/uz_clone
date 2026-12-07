from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from src.booking.models import Ticket
from src.db.enums import TicketStatus

from .models import Seat, Station, Train, TrainStop, Vagon


async def find_train(from_id: int, to_id: int, day: date, session: AsyncSession):
    TZ = ZoneInfo("Europe/Kyiv")
    start = datetime.combine(day, time.min, tzinfo=TZ)
    end = start + timedelta(days=1)

    dep = aliased(TrainStop)
    arr = aliased(TrainStop)

    dep_station = aliased(Station)
    arr_station = aliased(Station)
    stmt = (
        select(
            Train.id.label("train_id"),
            Train.journey_num,
            dep.departure_at,
            arr.arrive_at,
            dep.stop_order.label("from_stop_order"),
            arr.stop_order.label("to_stop_order"),
            dep_station.name.label("station_from"),
            arr_station.name.label("station_to"),
        )
        .select_from(dep)
        .join(arr, dep.train_id == arr.train_id)
        .join(Train, Train.id == dep.train_id)
        .join(dep_station, dep.station_id == dep_station.id)
        .join(arr_station, arr.station_id == arr_station.id)
        .where(
            dep.station_id == from_id,
            arr.station_id == to_id,
            dep.stop_order < arr.stop_order,
            dep.departure_at >= start,
            dep.departure_at < end,
        )
        .order_by(dep.departure_at)
    )
    res = await session.execute(stmt)
    return res.all()


async def find_places_by_train(
    from_order: int, to_order: int, train_id: int, session: AsyncSession
):
    stmt = (
        select(
            Vagon.id.label("vagon_id"),
            Vagon.vagon_num,
            Vagon.vagon_type,
            Vagon.count_places,
            Seat.id.label("seat_id"),
            Seat.price,
            Seat.seat_num,
            exists()
            .where(
                Ticket.seat_id == Seat.id,
                Ticket.status.in_(
                    (
                        TicketStatus.PAID,
                        TicketStatus.PENDING,
                    )
                ),
                func.int4range(Ticket.from_stop_order, Ticket.to_stop_order).op("&&")(
                    func.int4range(from_order, to_order)
                ),
            )
            .label("is_taken"),
        )
        .select_from(Vagon)
        .join(Seat, Seat.vagon_id == Vagon.id)
        .where(Vagon.train_id == train_id)
        .order_by(Vagon.vagon_num)
        .order_by(Seat.seat_num)
    )
    res = await session.execute(stmt)
    return res.all()
