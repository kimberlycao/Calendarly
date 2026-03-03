from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/calendarly"
    host: str = "0.0.0.0"
    port: int = 8000
    agent_url: str = "http://localhost:8000"

    model_config = {"env_file": ".env"}


settings = Settings()
