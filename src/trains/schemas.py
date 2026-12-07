from datetime import datetime

from pydantic import BaseModel, ConfigDict


class Train(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    train_id: int
    journey_num: str
    departure_at: datetime
    arrive_at: datetime
    from_stop_order: int
    to_stop_order: int
    station_from: str
    station_to: str
