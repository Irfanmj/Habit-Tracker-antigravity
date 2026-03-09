from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# ──────────────────────────────────────────────
# Habit Schemas
# ──────────────────────────────────────────────


class HabitCreate(BaseModel):
    """Schema for creating a new habit."""

    name: str = Field(..., min_length=1, max_length=100, description="Name of the habit")
    description: Optional[str] = Field(
        default="", max_length=500, description="Optional description"
    )
    frequency: str = Field(
        default="daily",
        pattern="^(daily|weekly)$",
        description="Frequency: daily or weekly",
    )


class HabitUpdate(BaseModel):
    """Schema for updating an existing habit."""

    name: Optional[str] = Field(
        default=None, min_length=1, max_length=100, description="Name of the habit"
    )
    description: Optional[str] = Field(
        default=None, max_length=500, description="Optional description"
    )
    frequency: Optional[str] = Field(
        default=None,
        pattern="^(daily|weekly)$",
        description="Frequency: daily or weekly",
    )


class HabitResponse(BaseModel):
    """Schema for returning a habit in API responses."""

    id: int
    name: str
    description: Optional[str]
    frequency: str
    created_at: datetime
    
    # Streak tracking info injected by service layer
    current_streak: int = 0
    longest_streak: int = 0
    is_broken: bool = False

    model_config = ConfigDict(from_attributes=True)


# ──────────────────────────────────────────────
# Habit Completion Schemas
# ──────────────────────────────────────────────


class HabitCompletionResponse(BaseModel):
    """Schema for returning a habit completion record."""

    id: int
    habit_id: int
    completed_at: datetime

    model_config = ConfigDict(from_attributes=True)
