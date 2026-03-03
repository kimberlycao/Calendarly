from starlette.applications import Starlette

from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore

from calendarly.agent.agent_card import build_agent_card
from calendarly.agent.executor import CalendarlyAgentExecutor


def build_a2a_app() -> Starlette:
    """Build the A2A Starlette ASGI application."""
    agent_card = build_agent_card()
    executor = CalendarlyAgentExecutor()
    task_store = InMemoryTaskStore()

    request_handler = DefaultRequestHandler(
        agent_executor=executor,
        task_store=task_store,
    )

    a2a_app = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler,
    )

    return a2a_app.build()
