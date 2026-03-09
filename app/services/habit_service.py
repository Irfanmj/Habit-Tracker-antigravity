from datetime import date
from typing import List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.habit_model import Habit, HabitCompletion
from app.repositories import habit_repository
from app.schemas.habit_schema import HabitCreate, HabitUpdate


def _inject_streaks(habit: Habit) -> Habit:
    """Calculate and inject streak information into the Habit model."""
    if not habit.completions:
        habit.current_streak = 0
        habit.longest_streak = 0
        habit.is_broken = False
        return habit

    # Unique completion dates sorted descending (latest first)
    dates = sorted(list(set(c.completed_at.date() for c in habit.completions)), reverse=True)
    today = date.today()
    
    max_gap_days = 1 if habit.frequency == "daily" else 7

    # Calculate longest streak
    longest = 0
    current_count = 1
    for i in range(1, len(dates)):
        # For weekly, allow up to 7 days between completions. For daily, exactly 1 day.
        # This is a simplified streak calculation.
        gap = (dates[i-1] - dates[i]).days
        if gap <= max_gap_days:
            current_count += 1
        else:
            if current_count > longest:
                longest = current_count
            current_count = 1
    if current_count > longest:
        longest = current_count
        
    habit.longest_streak = longest

    # Calculate current streak and is_broken
    days_since_last = (today - dates[0]).days
    
    if days_since_last > max_gap_days:
        habit.is_broken = True
        habit.current_streak = 0
    else:
        habit.is_broken = False
        # Count backwards from the latest completion
        curr = 1
        for i in range(1, len(dates)):
            gap = (dates[i-1] - dates[i]).days
            if gap <= max_gap_days:
                curr += 1
            else:
                break
        habit.current_streak = curr

    return habit


from datetime import date
from typing import List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.habit_model import Habit, HabitCompletion
from app.repositories import habit_repository
from app.schemas.habit_schema import HabitCreate, HabitUpdate


def _inject_streaks(habit: Habit) -> Habit:
    """Calculate and inject streak information into the Habit model."""
    if not habit.completions:
        habit.current_streak = 0
        habit.longest_streak = 0
        habit.is_broken = False
        return habit

    # Unique completion dates sorted descending (latest first)
    dates = sorted(list(set(c.completed_at.date() for c in habit.completions)), reverse=True)
    today = date.today()
    
    max_gap_days = 1 if habit.frequency == "daily" else 7

    # Calculate longest streak
    longest = 0
    current_count = 1
    for i in range(1, len(dates)):
        gap = (dates[i-1] - dates[i]).days
        if gap <= max_gap_days:
            current_count += 1
        else:
            if current_count > longest:
                longest = current_count
            current_count = 1
    if current_count > longest:
        longest = current_count
        
    habit.longest_streak = longest

    # Calculate current streak and is_broken
    days_since_last = (today - dates[0]).days
    
    if days_since_last > max_gap_days:
        habit.is_broken = True
        habit.current_streak = 0
    else:
        habit.is_broken = False
        curr = 1
        for i in range(1, len(dates)):
            gap = (dates[i-1] - dates[i]).days
            if gap <= max_gap_days:
                curr += 1
            else:
                break
        habit.current_streak = curr

    return habit


def create_habit(db: Session, habit_data: HabitCreate, user_id: str) -> Habit:
    """Create a new habit after applying business rules."""
    habit = habit_repository.create_habit(db, habit_data, user_id)
    return _inject_streaks(habit)


def get_habits(db: Session, user_id: str, skip: int = 0, limit: int = 100) -> List[Habit]:
    """Retrieve all habits."""
    habits = habit_repository.get_habits(db, user_id, skip=skip, limit=limit)
    return [_inject_streaks(h) for h in habits]


def get_habit_by_id(db: Session, habit_id: int, user_id: str) -> Habit:
    """
    Retrieve a habit by ID.
    Raises HTTPException 404 if not found or unauthorized.
    """
    habit = habit_repository.get_habit_by_id(db, habit_id, user_id)
    if habit is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Habit with id {habit_id} not found",
        )
    return _inject_streaks(habit)


def update_habit(db: Session, habit_id: int, habit_data: HabitUpdate, user_id: str) -> Habit:
    """
    Update an existing habit.
    Raises HTTPException 404 if not found or unauthorized.
    """
    updated_habit = habit_repository.update_habit(db, habit_id, habit_data, user_id)
    if updated_habit is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Habit with id {habit_id} not found",
        )
    return _inject_streaks(updated_habit)


def delete_habit(db: Session, habit_id: int, user_id: str) -> dict:
    """
    Delete a habit.
    Raises HTTPException 404 if not found or unauthorized.
    """
    deleted = habit_repository.delete_habit(db, habit_id, user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Habit with id {habit_id} not found",
        )
    return {"detail": f"Habit with id {habit_id} deleted successfully"}


def complete_habit(db: Session, habit_id: int, user_id: str) -> HabitCompletion:
    """
    Mark a habit as completed.
    Raises HTTPException 404 if habit not found or unauthorized.
    """
    completion = habit_repository.complete_habit(db, habit_id, user_id)
    if completion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Habit with id {habit_id} not found",
        )
    return completion


def get_completions(db: Session, habit_id: int, user_id: str) -> List[HabitCompletion]:
    """Get completion history for a habit (validates habit exists first)."""
    get_habit_by_id(db, habit_id, user_id)
    return habit_repository.get_completions(db, habit_id, user_id)


def get_today_habits(db: Session, user_id: str) -> List[Habit]:
    """Get habits that are due today."""
    habits = habit_repository.get_today_habits(db, user_id)
    return [_inject_streaks(h) for h in habits]
