import datetime
import uuid

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from calendarly.models import Availability, Event, User


async def check_availability(
    db: AsyncSession,
    user_email: str,
    date_start: datetime.date,
    date_end: datetime.date,
) -> str:
    """Return a text summary of free slots for a user in a date range."""
    result = await db.execute(select(User).where(User.email == user_email))
    user = result.scalar_one_or_none()
    if not user:
        return f"User {user_email} not found."

    # Fetch availability windows
    avail_result = await db.execute(
        select(Availability)
        .where(Availability.user_id == user.id)
        .order_by(Availability.day_of_week, Availability.start_time)
    )
    windows = avail_result.scalars().all()
    if not windows:
        return f"{user_email} has no availability windows configured."

    # Fetch existing events in the date range
    range_start = datetime.datetime.combine(date_start, datetime.time.min, tzinfo=datetime.timezone.utc)
    range_end = datetime.datetime.combine(date_end, datetime.time.max, tzinfo=datetime.timezone.utc)
    events_result = await db.execute(
        select(Event).where(
            and_(
                Event.user_id == user.id,
                Event.start_time < range_end,
                Event.end_time > range_start,
            )
        ).order_by(Event.start_time)
    )
    existing_events = events_result.scalars().all()

    # Build day-by-day summary
    lines = [f"Availability for {user_email} from {date_start} to {date_end}:"]
    current = date_start
    while current <= date_end:
        dow = current.weekday()  # 0=Mon..6=Sun
        day_windows = [w for w in windows if w.day_of_week == dow]
        if not day_windows:
            current += datetime.timedelta(days=1)
            continue

        day_events = [
            e for e in existing_events
            if e.start_time.date() <= current <= e.end_time.date()
        ]

        for w in day_windows:
            slot_start = datetime.datetime.combine(current, w.start_time, tzinfo=datetime.timezone.utc)
            slot_end = datetime.datetime.combine(current, w.end_time, tzinfo=datetime.timezone.utc)
            conflicts = [
                e for e in day_events
                if e.start_time < slot_end and e.end_time > slot_start
            ]
            if not conflicts:
                lines.append(
                    f"  {current.strftime('%a %b %d')}: {w.start_time.strftime('%H:%M')}-{w.end_time.strftime('%H:%M')} FREE"
                )
            else:
                lines.append(
                    f"  {current.strftime('%a %b %d')}: {w.start_time.strftime('%H:%M')}-{w.end_time.strftime('%H:%M')} BUSY ({len(conflicts)} event(s))"
                )

        current += datetime.timedelta(days=1)

    if len(lines) == 1:
        lines.append("  No availability windows match the requested date range.")

    return "\n".join(lines)


async def schedule_meeting(
    db: AsyncSession,
    organizer_email: str,
    participant_emails: list[str],
    title: str,
    start_time: datetime.datetime,
    end_time: datetime.datetime,
) -> str:
    """Create events for all participants if the slot is free. Returns confirmation or conflict info."""
    all_emails = [organizer_email] + [e for e in participant_emails if e != organizer_email]

    # Resolve users
    users: dict[str, User] = {}
    for email in all_emails:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if not user:
            return f"User {email} not found."
        users[email] = user

    # Check for conflicts
    conflicts = []
    for email, user in users.items():
        result = await db.execute(
            select(Event).where(
                and_(
                    Event.user_id == user.id,
                    Event.start_time < end_time,
                    Event.end_time > start_time,
                )
            )
        )
        if result.scalar_one_or_none():
            conflicts.append(email)

    if conflicts:
        return f"Scheduling conflict for: {', '.join(conflicts)}. The requested time slot overlaps with existing events."

    # Create events for all participants
    created_ids = []
    for email, user in users.items():
        event = Event(
            user_id=user.id,
            title=title,
            description=f"Organized by {organizer_email}",
            start_time=start_time,
            end_time=end_time,
        )
        db.add(event)
        await db.flush()
        created_ids.append(str(event.id))

    await db.commit()
    return (
        f"Meeting '{title}' scheduled for {start_time.strftime('%Y-%m-%d %H:%M')} - "
        f"{end_time.strftime('%H:%M')} with {len(users)} participant(s). "
        f"Event IDs: {', '.join(created_ids)}"
    )


async def cancel_meeting(db: AsyncSession, event_id: str) -> str:
    """Cancel (delete) an event by ID. Returns confirmation or not-found message."""
    try:
        uid = uuid.UUID(event_id)
    except ValueError:
        return f"Invalid event ID format: {event_id}"

    event = await db.get(Event, uid)
    if not event:
        return f"Event {event_id} not found."

    title = event.title
    await db.delete(event)
    await db.commit()
    return f"Event '{title}' (ID: {event_id}) has been cancelled."
