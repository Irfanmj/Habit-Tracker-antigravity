from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.database.db import get_db
from app.schemas.habit_schema import (
    HabitCompletionResponse,
    HabitCreate,
    HabitResponse,
    HabitUpdate,
)
from app.services import habit_service

router = APIRouter(prefix="/habits", tags=["Habits"])


# ──────────────────────────────────────────────
# Habit CRUD Endpoints
# ──────────────────────────────────────────────


@router.post(
    "/",
    response_model=HabitResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new habit",
)
async def create_habit(
    habit: HabitCreate, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
) -> HabitResponse:
    """Create a new habit with name, description, and frequency."""
    return habit_service.create_habit(db, habit, user_id)


@router.get(
    "/",
    response_model=List[HabitResponse],
    summary="Get all habits",
)
async def get_habits(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
) -> List[HabitResponse]:
    """Retrieve all habits for the authenticated user."""
    return habit_service.get_habits(db, user_id, skip=skip, limit=limit)


@router.get(
    "/today",
    response_model=List[HabitResponse],
    summary="Get today's habits",
)
async def get_today_habits(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
) -> List[HabitResponse]:
    """Get habits that are due today for the authenticated user."""
    return habit_service.get_today_habits(db, user_id)


@router.get(
    "/{habit_id}",
    response_model=HabitResponse,
    summary="Get a habit by ID",
)
async def get_habit(
    habit_id: int, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
) -> HabitResponse:
    """Retrieve a specific habit by its ID."""
    return habit_service.get_habit_by_id(db, habit_id, user_id)


@router.put(
    "/{habit_id}",
    response_model=HabitResponse,
    summary="Update a habit",
)
async def update_habit(
    habit_id: int, 
    habit: HabitUpdate, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
) -> HabitResponse:
    """Update an existing habit. Only provided fields will be updated."""
    return habit_service.update_habit(db, habit_id, habit, user_id)


@router.delete(
    "/{habit_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a habit",
)
async def delete_habit(
    habit_id: int, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
) -> dict:
    """Delete a habit by its ID."""
    return habit_service.delete_habit(db, habit_id, user_id)


# ──────────────────────────────────────────────
# Habit Completion Endpoints
# ──────────────────────────────────────────────


@router.post(
    "/{habit_id}/complete",
    response_model=HabitCompletionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Mark habit as completed",
)
async def complete_habit(
    habit_id: int, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
) -> HabitCompletionResponse:
    """Mark a habit as completed for the current time."""
    return habit_service.complete_habit(db, habit_id, user_id)


@router.get(
    "/{habit_id}/completions",
    response_model=List[HabitCompletionResponse],
    summary="View completion history",
)
async def get_completions(
    habit_id: int, 
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
) -> List[HabitCompletionResponse]:
    """Get the completion history for a specific habit."""
    return habit_service.get_completions(db, habit_id, user_id)
