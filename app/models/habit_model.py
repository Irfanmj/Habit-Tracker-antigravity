from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database.base import Base


class Habit(Base):
    """SQLAlchemy model for the habits table."""

    __tablename__ = "habits"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(String, index=True, nullable=False)  # Firebase UID
    name = Column(String, nullable=False)
    description = Column(String, nullable=True, default="")
    frequency = Column(String, nullable=False, default="daily")  # daily | weekly
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship to completions
    completions = relationship(
        "HabitCompletion", back_populates="habit", cascade="all, delete-orphan"
    )


class HabitCompletion(Base):
    """SQLAlchemy model for tracking habit completions."""

    __tablename__ = "habit_completions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    habit_id = Column(Integer, ForeignKey("habits.id"), nullable=False)
    completed_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship back to habit
    habit = relationship("Habit", back_populates="completions")
