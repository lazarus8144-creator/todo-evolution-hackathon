"""
SP-T019: Database models using SQLModel

Defines the User and Task table schemas for PostgreSQL storage.
Implements multi-tenant isolation via user_id foreign key.
"""

import uuid
from datetime import datetime
from typing import Optional, Any
from sqlmodel import Field, SQLModel, Column
from sqlalchemy.dialects.postgresql import JSONB


class User(SQLModel, table=True):
    """
    User entity for authentication.

    Stores user accounts with secure password hashing.
    Primary entity for multi-tenant isolation.

    Attributes:
        id: UUID primary key (auto-generated)
        email: Unique email address (indexed)
        password_hash: Bcrypt hashed password (never store plain text)
        name: Optional display name
        is_active: Account status (default: true)
        created_at: Account creation timestamp
        updated_at: Last modification timestamp
    """

    __tablename__ = "users"

    # Primary key - UUID for security (not guessable)
    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        description="UUID primary key",
    )

    # Email - unique identifier for login
    email: str = Field(
        unique=True,
        index=True,
        nullable=False,
        max_length=255,
        description="User email address (unique, used for login)",
    )

    # Password hash - NEVER store plain passwords
    password_hash: str = Field(
        nullable=False,
        max_length=255,
        description="Bcrypt hashed password",
    )

    # Optional profile fields
    name: Optional[str] = Field(
        default=None,
        max_length=255,
        description="User display name (optional)",
    )

    # Account status
    is_active: bool = Field(
        default=True,
        nullable=False,
        description="Account active status",
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Account creation timestamp (UTC)",
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Last update timestamp (UTC)",
        sa_column_kwargs={"onupdate": datetime.utcnow},
    )

    class Config:
        """SQLModel configuration"""

        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "user@example.com",
                "name": "John Doe",
                "is_active": True,
                "created_at": "2026-01-09T10:30:00Z",
                "updated_at": "2026-01-09T10:30:00Z",
            }
        }


class Task(SQLModel, table=True):
    """
    Task entity for todo items.

    Stores user tasks with multi-tenant isolation enforced via user_id.
    All queries MUST filter by user_id to ensure users only access their own tasks.

    Attributes:
        id: Auto-increment primary key
        user_id: User identifier from JWT (enforces multi-tenancy)
        title: Task title (required, 1-500 characters)
        description: Optional task description (max 2000 characters)
        completed: Completion status (default: false)
        created_at: Task creation timestamp (auto-generated)
        updated_at: Last modification timestamp (auto-updated)
    """

    __tablename__ = "tasks"  # Explicit table name

    # Primary key - auto-increment integer
    id: Optional[int] = Field(default=None, primary_key=True)

    # User association - CRITICAL for multi-tenant isolation
    # This field is indexed for efficient user-scoped queries
    user_id: str = Field(index=True, nullable=False, description="Owner user ID from JWT")

    # Task fields
    title: str = Field(
        max_length=500,
        nullable=False,
        description="Task title (1-500 characters)",
    )

    description: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="Task description (optional, max 2000 characters)",
    )

    completed: bool = Field(
        default=False,
        nullable=False,
        description="Task completion status",
    )

    # Timestamps - automatically managed
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Task creation timestamp (UTC)",
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Last update timestamp (UTC)",
        sa_column_kwargs={"onupdate": datetime.utcnow},
    )

    class Config:
        """SQLModel configuration"""

        json_schema_extra = {
            "example": {
                "id": 123,
                "user_id": "user_abc123",
                "title": "Complete project report",
                "description": "Finish Q4 report by Friday",
                "completed": False,
                "created_at": "2026-01-08T10:30:00Z",
                "updated_at": "2026-01-08T10:30:00Z",
            }
        }


# Phase 3: AI Chatbot Models

class Conversation(SQLModel, table=True):
    """
    Conversation entity for chat sessions.

    Stores chat conversations with user isolation (multi-tenancy).
    Each conversation belongs to exactly one user.

    Attributes:
        id: UUID primary key (auto-generated)
        user_id: Owner's user ID (enforces multi-tenancy)
        started_at: Conversation start timestamp
        last_message_at: Last message timestamp
        context_summary: Optional JSON summary for context
        is_active: Active status (default: True)
    """

    __tablename__ = "conversations"

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        max_length=36,
        description="UUID primary key",
    )

    user_id: str = Field(
        index=True,
        nullable=False,
        max_length=255,
        description="Owner user ID from JWT (enforces multi-tenancy)",
    )

    started_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Conversation start timestamp (UTC)",
    )

    last_message_at: Optional[datetime] = Field(
        default=None,
        description="Last message timestamp (UTC)",
    )

    context_summary: Optional[Any] = Field(
        default=None,
        sa_column=Column(JSONB, nullable=True),
        description="Context summary for conversation",
    )

    is_active: bool = Field(
        default=True,
        nullable=False,
        description="Conversation active status",
    )

    class Config:
        """SQLModel configuration"""
        json_schema_extra = {
            "example": {
                "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "user_id": "550e8400-e29b-41d4-a716-446655440000",
                "started_at": "2026-01-20T10:30:00Z",
                "last_message_at": "2026-01-20T11:45:00Z",
                "is_active": True,
            }
        }


class AIMessage(SQLModel, table=True):
    """
    Message entity for conversation exchanges.

    Stores individual messages in a conversation with role attribution.
    Tool calls are stored for audit trail and replay.

    Attributes:
        id: UUID primary key (auto-generated)
        conversation_id: Parent conversation UUID
        role: Message role (user, assistant, tool)
        content: Message text content
        tool_calls: Optional JSONB for tool invocation metadata
        tool_results: Optional JSONB for tool execution results
        tokens_used: Optional token count for the message
        created_at: Message timestamp
    """

    __tablename__ = "ai_messages"

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        max_length=36,
        description="UUID primary key",
    )

    conversation_id: str = Field(
        index=True,
        nullable=False,
        max_length=36,
        foreign_key="conversations.id",
        description="Parent conversation UUID",
    )

    role: str = Field(
        max_length=20,
        nullable=False,
        description="Message role: user, assistant, or tool",
    )

    content: str = Field(
        nullable=False,
        description="Message text content",
    )

    tool_calls: Optional[Any] = Field(
        default=None,
        sa_column=Column(JSONB, nullable=True),
        description="Tool invocation metadata (for audit trail)",
    )

    tool_results: Optional[Any] = Field(
        default=None,
        sa_column=Column(JSONB, nullable=True),
        description="Tool execution results",
    )

    tokens_used: Optional[int] = Field(
        default=None,
        description="Token count for the message",
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Message timestamp (UTC)",
    )

    class Config:
        """SQLModel configuration"""
        json_schema_extra = {
            "example": {
                "id": "f1e2d3c4-b5a6-7890-fedc-ba0987654321",
                "conversation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "role": "user",
                "content": "Add groceries to my todo list",
                "tool_calls": None,
                "created_at": "2026-01-20T10:31:00Z",
            }
        }
