import uuid
import datetime

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    firebase_uid: str
    email: EmailStr
    display_name: str | None = None
    timezone: str = "UTC"


class UserResponse(BaseModel):
    id: uuid.UUID
    firebase_uid: str
    email: str
    display_name: str | None
    timezone: str
    created_at: datetime.datetime

    model_config = {"from_attributes": True}
