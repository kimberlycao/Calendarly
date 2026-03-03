from a2a.types import AgentCapabilities, AgentCard, AgentSkill

from calendarly.config import settings


def build_agent_card() -> AgentCard:
    skills = [
        AgentSkill(
            id="check_availability",
            name="Check Availability",
            description="Query free time slots for a user within a date range.",
            tags=["scheduling", "availability"],
            examples=[
                "Check availability for alice@example.com next Monday",
                "What times is bob@example.com free on 2026-03-10?",
            ],
        ),
        AgentSkill(
            id="schedule_meeting",
            name="Schedule Meeting",
            description="Create a calendar event for participants if the requested time slot is free.",
            tags=["scheduling", "meeting"],
            examples=[
                "Schedule a meeting with alice@example.com tomorrow at 2pm for 1 hour",
                "Book a 30-min sync with bob@example.com on March 10 at 10am",
            ],
        ),
        AgentSkill(
            id="cancel_meeting",
            name="Cancel Meeting",
            description="Cancel (delete) an existing calendar event by its ID.",
            tags=["scheduling", "cancellation"],
            examples=[
                "Cancel meeting abc-123",
                "Delete event xyz-456",
            ],
        ),
    ]

    return AgentCard(
        name="Calendarly",
        description=(
            "An AI scheduling agent that manages calendar events and availability. "
            "It can check free time slots, schedule meetings between participants, "
            "and cancel existing events."
        ),
        url=settings.agent_url,
        version="0.1.0",
        capabilities=AgentCapabilities(streaming=False),
        default_input_modes=["text"],
        default_output_modes=["text"],
        skills=skills,
    )
