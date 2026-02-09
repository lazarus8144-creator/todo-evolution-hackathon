"""SQLModel database models for Phase 5 with advanced features."""
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Field, Relationship, SQLModel


class PriorityLevel(str, Enum):
    """Task priority levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class RecurrenceFrequency(str, Enum):
    """Recurrence frequency options."""

    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
    CUSTOM = "custom"


# Association table for Task-Tag many-to-many relationship
class TaskTag(SQLModel, table=True):
    """Association table for Task and Tag relationship."""

    __tablename__ = "task_tags"

    task_id: UUID = Field(foreign_key="tasks.id", primary_key=True)
    tag_id: UUID = Field(foreign_key="tags.id", primary_key=True)


class User(SQLModel, table=True):
    """User model for authentication."""

    __tablename__ = "users"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True, max_length=255)
    hashed_password: str = Field(max_length=255)
    full_name: Optional[str] = Field(default=None, max_length=255)
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    tasks: list["Task"] = Relationship(back_populates="owner")
    categories: list["Category"] = Relationship(back_populates="owner")
    tags: list["Tag"] = Relationship(back_populates="owner")


class Category(SQLModel, table=True):
    """Category model for organizing tasks."""

    __tablename__ = "categories"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(max_length=100, index=True)
    description: Optional[str] = Field(default=None, max_length=500)
    color: Optional[str] = Field(default=None, max_length=7)  # Hex color code
    owner_id: UUID = Field(foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    owner: User = Relationship(back_populates="categories")
    tasks: list["Task"] = Relationship(back_populates="category")


class Tag(SQLModel, table=True):
    """Tag model for labeling tasks."""

    __tablename__ = "tags"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(max_length=50, index=True)
    color: Optional[str] = Field(default=None, max_length=7)  # Hex color code
    owner_id: UUID = Field(foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    owner: User = Relationship(back_populates="tags")
    tasks: list["Task"] = Relationship(back_populates="tags", link_model=TaskTag)


class RecurrenceRule(SQLModel, table=True):
    """Recurrence rule for repeating tasks."""

    __tablename__ = "recurrence_rules"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    frequency: RecurrenceFrequency = Field(default=RecurrenceFrequency.DAILY)
    interval: int = Field(default=1, ge=1)  # Every N days/weeks/months/years
    days_of_week: Optional[str] = Field(default=None)  # Comma-separated: "mon,tue,wed"
    day_of_month: Optional[int] = Field(default=None, ge=1, le=31)
    month_of_year: Optional[int] = Field(default=None, ge=1, le=12)
    end_date: Optional[datetime] = Field(default=None)
    max_occurrences: Optional[int] = Field(default=None, ge=1)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    task: "Task" = Relationship(back_populates="recurrence_rule")


class Reminder(SQLModel, table=True):
    """Reminder for tasks."""

    __tablename__ = "reminders"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    task_id: UUID = Field(foreign_key="tasks.id")
    remind_at: datetime = Field(index=True)
    is_sent: bool = Field(default=False)
    sent_at: Optional[datetime] = Field(default=None)
    notification_type: str = Field(default="email", max_length=50)  # email, push, sms
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    task: "Task" = Relationship(back_populates="reminders")


class Task(SQLModel, table=True):
    """Task model with advanced properties."""

    __tablename__ = "tasks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    title: str = Field(max_length=255, index=True)
    description: Optional[str] = Field(default=None)
    completed: bool = Field(default=False, index=True)

    # Advanced properties
    due_date: Optional[datetime] = Field(default=None, index=True)
    priority: PriorityLevel = Field(default=PriorityLevel.MEDIUM, index=True)
    estimated_duration: Optional[int] = Field(default=None)  # In minutes

    # Relationships
    owner_id: UUID = Field(foreign_key="users.id")
    category_id: Optional[UUID] = Field(default=None, foreign_key="categories.id")
    recurrence_rule_id: Optional[UUID] = Field(
        default=None, foreign_key="recurrence_rules.id"
    )
    parent_task_id: Optional[UUID] = Field(default=None, foreign_key="tasks.id")

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = Field(default=None)

    # Relationship definitions
    owner: User = Relationship(back_populates="tasks")
    category: Optional[Category] = Relationship(back_populates="tasks")
    tags: list[Tag] = Relationship(back_populates="tasks", link_model=TaskTag)
    recurrence_rule: Optional[RecurrenceRule] = Relationship(back_populates="task")
    reminders: list[Reminder] = Relationship(back_populates="task")
    subtasks: list["Task"] = Relationship(
        sa_relationship_kwargs={"foreign_keys": "[Task.parent_task_id]"}
    )
