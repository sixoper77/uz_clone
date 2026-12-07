from datetime import date

from fastapi import APIRouter, status
from fastapi.exceptions import HTTPException

from src.db.models import SessionDep

from .requests import find_train
from .schemas import Train

router = APIRouter(prefix="/trips", tags=["trips"])


@router.get("/search", response_model=list[Train])
async def search_trip(
    from_station_id: int,
    to_station_id: int,
    day: date,
    session: SessionDep,
):
    if from_station_id == to_station_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Departure and arrival stations must differ",
        )
    return await find_train(from_station_id, to_station_id, day, session)

