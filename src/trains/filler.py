import asyncio
from datetime import UTC, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from src.db.enums import VagonType
from src.db.models import async_session, get_db

from .models import Seat, Station, Train, TrainStop, Vagon
from .routes import ROUTES, STATIONS


async def fill_stations(session: AsyncSession):
    stations = [Station(name=name) for name in STATIONS]
    session.add_all(stations)
    await session.flush()
    station_map = {s.name: s.id for s in stations}
    trains = [Train(journey_num=num) for num in ROUTES]
    session.add_all(trains)
    await session.flush()
    vagons = [
        Vagon(
            train_id=t.id,
            vagon_num=num,
            vagon_type=VagonType.COUPE,
            count_places=36,
        )
        for t in trains
        for num in range(1, 6)
    ]
    session.add_all(vagons)
    await session.flush()
    seats = [
        Seat(vagon_id=v.id, price=Decimal("350.00"), seat_num=num)
        for v in vagons
        for num in range(1, v.count_places + 1)
    ]
    session.add_all(seats)

    start_dt = datetime(2026, 12, 1, 0, tzinfo=UTC)
    train_stops: list[TrainStop] = []
    for train in trains:
        route_station = ROUTES[train.journey_num]
        last_order = len(route_station)
        current_time = start_dt
        for stop_order, station_name in enumerate(route_station, start=1):
            if stop_order == 1:
                arrive_at = None
                departure_at = current_time
            elif stop_order == last_order:
                arrive_at = current_time
                departure_at = None
            else:
                arrive_at = current_time
                departure_at = current_time + timedelta(minutes=10)
            train_stops.append(
                TrainStop(
                    train_id=train.id,
                    station_id=station_map[station_name],
                    stop_order=stop_order,
                    departure_at=departure_at,
                    arrive_at=arrive_at,
                )
            )
            if departure_at is not None:
                current_time = departure_at + timedelta(hours=2)
    session.add_all(train_stops)
    await session.commit()


async def main():
    async with async_session() as session:
        await fill_stations(session)


asyncio.run(main())
