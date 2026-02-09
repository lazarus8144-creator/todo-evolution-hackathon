"""Pydantic schemas for API request/response validation."""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .database import PriorityLevel, RecurrenceFrequency


# ============ User Schemas ============
class UserCreate(BaseModel):
    """Schema for user registration."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
    full_name: Optional[str] = Field(default=None, max_length=255)


class UserResponse(BaseModel):
    """Schema for user response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    full_name: Optional[str]
    is_active: bool
    created_at: datetime


# ============ Auth Schemas ============
class Token(BaseModel):
    """JWT token response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """JWT token payload data."""

    user_id: Optional[UUID] = None
    email: Optional[str] = None


class LoginRequest(BaseModel):
    """Login request schema."""

    email: EmailStr
    password: str


# ============ Tag Schemas ============
class TagCreate(BaseModel):
    """Schema for creating a tag."""

    name: str = Field(max_length=50)
    color: Optional[str] = Field(default=None, max_length=7, pattern=r"^#[0-9A-Fa-f]{6}$")


class TagResponse(BaseModel):
    """Schema for tag response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    color: Optional[str]
    created_at: datetime


# ============ Category Schemas ============
class CategoryCreate(BaseModel):
    """Schema for creating a category."""

    name: str = Field(max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    color: Optional[str] = Field(default=None, max_length=7, pattern=r"^#[0-9A-Fa-f]{6}$")


class CategoryResponse(BaseModel):
    """Schema for category response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str]
    color: Optional[str]
    created_at: datetime


# ============ Recurrence Schemas ============
class RecurrenceRuleCreate(BaseModel):
    """Schema for creating a recurrence rule."""

    frequency: RecurrenceFrequency = RecurrenceFrequency.DAILY
    interval: int = Field(default=1, ge=1)
    days_of_week: Optional[str] = None  # Comma-separated: "mon,tue,wed"
    day_of_month: Optional[int] = Field(default=None, ge=1, le=31)
    month_of_year: Optional[int] = Field(default=None, ge=1, le=12)
    end_date: Optional[datetime] = None
    max_occurrences: Optional[int] = Field(default=None, ge=1)


class RecurrenceRuleResponse(BaseModel):
    """Schema for recurrence rule response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    frequency: RecurrenceFrequency
    interval: int
    days_of_week: Optional[str]
    day_of_month: Optional[int]
    month_of_year: Optional[int]
    end_date: Optional[datetime]
    max_occurrences: Optional[int]


# ============ Reminder Schemas ============
class ReminderCreate(BaseModel):
    """Schema for creating a reminder."""

    remind_at: datetime
    notification_type: str = Field(default="email", max_length=50)


class ReminderResponse(BaseModel):
    """Schema for reminder response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    remind_at: datetime
    is_sent: bool
    sent_at: Optional[datetime]
    notification_type: str


# ============ Task Schemas ============
class TaskCreate(BaseModel):
    """Schema for creating a task."""

    title: str = Field(max_length=255)
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: PriorityLevel = PriorityLevel.MEDIUM
    estimated_duration: Optional[int] = Field(default=None, ge=1)  # In minutes
    category_id: Optional[UUID] = None
    tag_ids: list[UUID] = Field(default_factory=list)
    parent_task_id: Optional[UUID] = None
    recurrence: Optional[RecurrenceRuleCreate] = None
    reminders: list[ReminderCreate] = Field(default_factory=list)


class TaskUpdate(BaseModel):
    """Schema for updating a task."""

    title: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = None
    completed: Optional[bool] = None
    due_date: Optional[datetime] = None
    priority: Optional[PriorityLevel] = None
    estimated_duration: Optional[int] = Field(default=None, ge=1)
    category_id: Optional[UUID] = None
    tag_ids: Optional[list[UUID]] = None


class TaskResponse(BaseModel):
    """Schema for task response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: Optional[str]
    completed: bool
    due_date: Optional[datetime]
    priority: PriorityLevel
    estimated_duration: Optional[int]
    category: Optional[CategoryResponse]
    tags: list[TagResponse]
    reminders: list[ReminderResponse]
    recurrence_rule: Optional[RecurrenceRuleResponse]
    parent_task_id: Optional[UUID]
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]


class TaskListResponse(BaseModel):
    """Schema for paginated task list response."""

    items: list[TaskResponse]
    total: int
    page: int
    page_size: int
    pages: int


# ============ Search/Filter Schemas ============
class TaskFilter(BaseModel):
    """Schema for task filtering."""

    search: Optional[str] = None
    completed: Optional[bool] = None
    priority: Optional[list[PriorityLevel]] = None
    category_id: Optional[UUID] = None
    tag_ids: Optional[list[UUID]] = None
    due_date_from: Optional[datetime] = None
    due_date_to: Optional[datetime] = None
    sort_by: str = Field(default="created_at")
    sort_order: str = Field(default="desc", pattern=r"^(asc|desc)$")
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


# ============ Chat Schemas ============
class ChatMessage(BaseModel):
    """Schema for chat message."""

    content: str = Field(max_length=4000)


class ChatResponse(BaseModel):
    """Schema for chat response."""

    message: str
    actions_taken: list[str] = Field(default_factory=list)
