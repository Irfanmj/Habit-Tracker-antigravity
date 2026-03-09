import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.habit_routes import router as habit_router
from app.core.config import settings
from app.database.base import Base
from app.database.db import engine

# Import models so they are registered with Base.metadata
from app.models import habit_model  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events for the application."""
    # Startup: create database tables
    Base.metadata.create_all(bind=engine)
    # Ensure static directory exists
    os.makedirs("app/static", exist_ok=True)
    yield
    # Shutdown: cleanup if needed


app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# Include routers
app.include_router(habit_router, prefix=settings.API_V1_PREFIX)

# Ensure static dir exists before mounting (fallback)
os.makedirs("app/static", exist_ok=True)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/", include_in_schema=False)
async def root():
    """Serve the frontend application."""
    index_path = os.path.join("app", "static", "index.html")
    if not os.path.exists(index_path):
        return {"message": "Frontend not found. Please create app/static/index.html"}
    return FileResponse(index_path)
