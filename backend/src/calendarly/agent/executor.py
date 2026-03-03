import datetime
import re

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.utils import new_agent_text_message

from calendarly.database import async_session
from calendarly.agent.skills import cancel_meeting, check_availability, schedule_meeting


class CalendarlyAgentExecutor(AgentExecutor):
    """A2A agent executor for Calendarly scheduling operations.

    MVP uses keyword-based intent routing; upgrade path is LLM-based extraction.
    """

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        # Extract text from the user message
        user_text = self._extract_text(context)
        if not user_text:
            event_queue.enqueue_event(
                new_agent_text_message("I didn't receive any text input. Please send a text message.")
            )
            return

        text_lower = user_text.lower()

        async with async_session() as db:
            if "cancel" in text_lower:
                response = await self._handle_cancel(db, user_text)
            elif "schedule" in text_lower or "book" in text_lower:
                response = await self._handle_schedule(db, user_text)
            elif "availability" in text_lower or "free" in text_lower or "available" in text_lower:
                response = await self._handle_availability(db, user_text)
            else:
                response = (
                    "I can help with scheduling! Try:\n"
                    "- 'Check availability for user@example.com from 2026-03-10 to 2026-03-14'\n"
                    "- 'Schedule a meeting titled Sync with user@example.com from 2026-03-10T14:00 to 2026-03-10T15:00'\n"
                    "- 'Cancel meeting <event-id>'"
                )

        await event_queue.enqueue_event(new_agent_text_message(response))

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        event_queue.enqueue_event(
            new_agent_text_message("Task cancellation acknowledged.")
        )

    def _extract_text(self, context: RequestContext) -> str | None:
        message = context.message
        if message and message.parts:
            for part in message.parts:
                if part.root.kind == "text":
                    return part.root.text
        return None

    async def _handle_availability(self, db, text: str) -> str:
        email = self._extract_email(text)
        if not email:
            return "Please provide a user email address. Example: 'Check availability for user@example.com from 2026-03-10 to 2026-03-14'"

        dates = self._extract_dates(text)
        if len(dates) < 2:
            today = datetime.date.today()
            dates = [today, today + datetime.timedelta(days=7)]

        return await check_availability(db, email, dates[0], dates[1])

    async def _handle_schedule(self, db, text: str) -> str:
        emails = self._extract_all_emails(text)
        if not emails:
            return "Please provide participant email(s). Example: 'Schedule meeting titled Sync with user@example.com from 2026-03-10T14:00 to 2026-03-10T15:00'"

        datetimes = self._extract_datetimes(text)
        if len(datetimes) < 2:
            return "Please provide start and end times in ISO format (YYYY-MM-DDTHH:MM)."

        title_match = re.search(r"titled?\s+['\"]?(.+?)['\"]?\s+(?:with|from)", text, re.IGNORECASE)
        title = title_match.group(1).strip() if title_match else "Meeting"

        organizer = emails[0]
        participants = emails[1:] if len(emails) > 1 else []

        return await schedule_meeting(db, organizer, participants, title, datetimes[0], datetimes[1])

    async def _handle_cancel(self, db, text: str) -> str:
        uuid_match = re.search(
            r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",
            text,
            re.IGNORECASE,
        )
        if not uuid_match:
            return "Please provide the event ID to cancel. Example: 'Cancel meeting 550e8400-e29b-41d4-a716-446655440000'"
        return await cancel_meeting(db, uuid_match.group(0))

    @staticmethod
    def _extract_email(text: str) -> str | None:
        match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
        return match.group(0) if match else None

    @staticmethod
    def _extract_all_emails(text: str) -> list[str]:
        return re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)

    @staticmethod
    def _extract_dates(text: str) -> list[datetime.date]:
        matches = re.findall(r"\d{4}-\d{2}-\d{2}", text)
        dates = []
        for m in matches:
            try:
                dates.append(datetime.date.fromisoformat(m))
            except ValueError:
                continue
        return dates

    @staticmethod
    def _extract_datetimes(text: str) -> list[datetime.datetime]:
        matches = re.findall(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", text)
        datetimes = []
        for m in matches:
            try:
                dt = datetime.datetime.fromisoformat(m)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=datetime.timezone.utc)
                datetimes.append(dt)
            except ValueError:
                continue
        return datetimes
