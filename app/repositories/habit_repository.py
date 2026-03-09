from datetime import datetime, date
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.habit_model import Habit, HabitCompletion
from app.schemas.habit_schema import HabitCreate, HabitUpdate


def create_habit(db: Session, habit_data: HabitCreate, user_id: str) -> Habit:
    """Create a new habit in the database for a specific user."""
    db_habit = Habit(
        user_id=user_id,
        name=habit_data.name,
        description=habit_data.description,
        frequency=habit_data.frequency,
    )
    db.add(db_habit)
    db.commit()
    db.refresh(db_habit)
    return db_habit


def get_habits(db: Session, user_id: str, skip: int = 0, limit: int = 100) -> List[Habit]:
    """Retrieve all habits for a specific user with optional pagination."""
    return db.query(Habit).filter(Habit.user_id == user_id).offset(skip).limit(limit).all()


def get_habit_by_id(db: Session, habit_id: int, user_id: str) -> Optional[Habit]:
    """Retrieve a single habit by its ID, ensuring it belongs to the user."""
    return db.query(Habit).filter(Habit.id == habit_id, Habit.user_id == user_id).first()


def update_habit(db: Session, habit_id: int, habit_data: HabitUpdate, user_id: str) -> Optional[Habit]:
    """Update an existing habit. Only updates fields that are provided."""
    db_habit = get_habit_by_id(db, habit_id, user_id)
    if db_habit is None:
        return None

    update_fields = habit_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(db_habit, field, value)

    db.commit()
    db.refresh(db_habit)
    return db_habit


def delete_habit(db: Session, habit_id: int, user_id: str) -> bool:
    """Delete a habit by its ID. Returns True if deleted, False if not found."""
    db_habit = get_habit_by_id(db, habit_id, user_id)
    if db_habit is None:
        return False

    db.delete(db_habit)
    db.commit()
    return True


def complete_habit(db: Session, habit_id: int, user_id: str) -> Optional[HabitCompletion]:
    """Mark a habit as completed (creates a completion record)."""
    db_habit = get_habit_by_id(db, habit_id, user_id)
    if db_habit is None:
        return None

    completion = HabitCompletion(habit_id=habit_id)
    db.add(completion)
    db.commit()
    db.refresh(completion)
    return completion


def get_completions(db: Session, habit_id: int, user_id: str) -> List[HabitCompletion]:
    """Get all completion records for a specific habit belonging to the user."""
    # We join with Habit to ensure the habit belongs to the user_id
    return (
        db.query(HabitCompletion)
        .join(Habit, Habit.id == HabitCompletion.habit_id)
        .filter(HabitCompletion.habit_id == habit_id, Habit.user_id == user_id)
        .order_by(HabitCompletion.completed_at.desc())
        .all()
    )


def get_today_habits(db: Session, user_id: str) -> List[Habit]:
    """Get all habits for the user that are due today."""
    today = date.today()
    habits = db.query(Habit).filter(Habit.user_id == user_id).all()

    # Filter habits that are due today:
    # - Daily habits are always due
    # - Weekly habits are due on Mondays (weekday 0)
    result = []
    for habit in habits:
        if habit.frequency == "daily":
            result.append(habit)
        elif habit.frequency == "weekly" and today.weekday() == 0:
            result.append(habit)

    return result
