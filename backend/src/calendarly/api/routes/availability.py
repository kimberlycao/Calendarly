import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from calendarly.api.deps import get_db
from calendarly.models import Availability
from calendarly.schemas import AvailabilityCreate, AvailabilityResponse

router = APIRouter(prefix="/availability", tags=["availability"])


@router.get("/{user_id}", response_model=list[AvailabilityResponse])
async def get_availability(user_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Availability)
        .where(Availability.user_id == user_id)
        .order_by(Availability.day_of_week, Availability.start_time)
    )
    return result.scalars().all()


@router.put("/{user_id}", response_model=list[AvailabilityResponse])
async def set_availability(
    user_id: uuid.UUID,
    windows: list[AvailabilityCreate],
    db: AsyncSession = Depends(get_db),
):
    # Replace all availability windows for this user
    await db.execute(delete(Availability).where(Availability.user_id == user_id))
    new_rows = [
        Availability(user_id=user_id, **window.model_dump()) for window in windows
    ]
    db.add_all(new_rows)
    await db.commit()
    # Re-fetch to return generated ids/timestamps
    result = await db.execute(
        select(Availability)
        .where(Availability.user_id == user_id)
        .order_by(Availability.day_of_week, Availability.start_time)
    )
    return result.scalars().all()
