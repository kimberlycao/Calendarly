import uuid
import datetime

from pydantic import BaseModel


class AvailabilityCreate(BaseModel):
    day_of_week: int  # 0=Mon..6=Sun
    start_time: datetime.time
    end_time: datetime.time


class AvailabilityResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    day_of_week: int
    start_time: datetime.time
    end_time: datetime.time

    model_config = {"from_attributes": True}
