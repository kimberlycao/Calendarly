import uuid
import datetime

from pydantic import BaseModel


class EventCreate(BaseModel):
    user_id: uuid.UUID
    title: str
    description: str | None = None
    start_time: datetime.datetime
    end_time: datetime.datetime
    notes: str | None = None


class EventUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    start_time: datetime.datetime | None = None
    end_time: datetime.datetime | None = None
    notes: str | None = None


class EventResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    description: str | None
    start_time: datetime.datetime
    end_time: datetime.datetime
    notes: str | None
    created_at: datetime.datetime

    model_config = {"from_attributes": True}
