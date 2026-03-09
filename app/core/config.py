from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration settings."""

    APP_NAME: str = "Habit Tracker API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "A professional Habit Tracker built with FastAPI"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"
    DATABASE_URL: str = "sqlite:///./habits.db"

    class Config:
        env_file = ".env"


settings = Settings()
