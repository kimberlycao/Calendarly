import uvicorn
from fastapi import FastAPI
from starlette.applications import Starlette
from starlette.routing import Mount

from calendarly.api.router import api_router
from calendarly.agent.server import build_a2a_app
from calendarly.config import settings

# FastAPI app for REST endpoints
rest_app = FastAPI(title="Calendarly API", version="0.1.0", docs_url="/docs")
rest_app.include_router(api_router)

# A2A Starlette app for agent protocol
a2a_app = build_a2a_app()

# Root app: mounts REST at /api, A2A at root
app = Starlette(
    routes=[
        Mount("/api", app=rest_app),
        Mount("/", app=a2a_app),
    ],
)


if __name__ == "__main__":
    uvicorn.run(
        "calendarly.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
    )
