# Phase 1 Data Model: AI-Powered Todo Chatbot

**Feature Branch**: `001-phase3-ai-chatbot`
**Date**: 2026-01-20
**Spec Reference**: [spec.md](./spec.md)
**Research Reference**: [research.md](./research.md)

## Overview

This document defines the data models and database schema for Phase 3 conversation persistence. All changes are additive-only per Constitution Principle VI (Database Compatibility).

---

## 1. Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         PHASE 2 (UNCHANGED)                              │
│                                                                         │
│  ┌──────────────────────────┐        ┌──────────────────────────┐      │
│  │         users            │        │         tasks            │      │
│  ├──────────────────────────┤        ├──────────────────────────┤      │
│  │ id: UUID (PK)            │◀──────▶│ id: SERIAL (PK)          │      │
│  │ email: VARCHAR(255)      │        │ user_id: VARCHAR (FK)    │      │
│  │ password_hash: VARCHAR   │        │ title: VARCHAR(500)      │      │
│  │ name: VARCHAR(255)       │        │ description: VARCHAR     │      │
│  │ is_active: BOOLEAN       │        │ completed: BOOLEAN       │      │
│  │ created_at: TIMESTAMP    │        │ created_at: TIMESTAMP    │      │
│  │ updated_at: TIMESTAMP    │        │ updated_at: TIMESTAMP    │      │
│  └──────────────────────────┘        └──────────────────────────┘      │
│                │                                                        │
└────────────────┼────────────────────────────────────────────────────────┘
                 │
                 │ 1:N
                 │
┌────────────────┼────────────────────────────────────────────────────────┐
│                │              PHASE 3 (NEW)                              │
│                ▼                                                        │
│  ┌──────────────────────────┐                                          │
│  │      conversations       │                                          │
│  ├──────────────────────────┤                                          │
│  │ id: UUID (PK)            │                                          │
│  │ user_id: VARCHAR (FK)    │◀─── User isolation (multi-tenancy)       │
│  │ title: VARCHAR(255)      │                                          │
│  │ is_archived: BOOLEAN     │                                          │
│  │ created_at: TIMESTAMP    │                                          │
│  │ updated_at: TIMESTAMP    │                                          │
│  └──────────────────────────┘                                          │
│                │                                                        │
│                │ 1:N                                                    │
│                ▼                                                        │
│  ┌──────────────────────────┐                                          │
│  │        messages          │                                          │
│  ├──────────────────────────┤                                          │
│  │ id: UUID (PK)            │                                          │
│  │ conversation_id: UUID    │◀─── Cascade delete with conversation     │
│  │ role: VARCHAR(20)        │                                          │
│  │ content: TEXT            │                                          │
│  │ tool_calls: JSONB        │◀─── Audit trail for AI tool invocations  │
│  │ created_at: TIMESTAMP    │                                          │
│  └──────────────────────────┘                                          │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Database Schema (SQL)

### 2.1 Conversations Table

```sql
-- Migration: 003_add_conversations_table.py

CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR NOT NULL,
    title VARCHAR(255) NOT NULL,
    is_archived BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),

    -- Foreign key to users table (Phase 2)
    CONSTRAINT fk_conversations_user
        FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE
);

-- Index for user-scoped queries (multi-tenancy performance)
CREATE INDEX idx_conversations_user_id ON conversations(user_id);

-- Index for listing non-archived conversations
CREATE INDEX idx_conversations_user_active ON conversations(user_id, is_archived)
    WHERE is_archived = FALSE;

-- Index for ordering by most recent activity
CREATE INDEX idx_conversations_updated ON conversations(user_id, updated_at DESC);
```

### 2.2 Messages Table

```sql
-- Migration: 004_add_messages_table.py

CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL,
    role VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    tool_calls JSONB,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),

    -- Foreign key to conversations with cascade delete
    CONSTRAINT fk_messages_conversation
        FOREIGN KEY (conversation_id)
        REFERENCES conversations(id)
        ON DELETE CASCADE,

    -- Role validation
    CONSTRAINT chk_message_role
        CHECK (role IN ('user', 'assistant', 'system'))
);

-- Index for loading conversation messages
CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);

-- Index for chronological ordering within conversation
CREATE INDEX idx_messages_conversation_created ON messages(conversation_id, created_at);
```

---

## 3. SQLModel Entities (Python)

### 3.1 Conversation Model

```python
# src/models/database.py (additions)

import uuid
from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel
from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB


class Conversation(SQLModel, table=True):
    """
    Conversation entity for chat sessions.

    Stores chat conversations with user isolation (multi-tenancy).
    Each conversation belongs to exactly one user.

    Attributes:
        id: UUID primary key (auto-generated)
        user_id: Owner's user ID (enforces multi-tenancy)
        title: Conversation title (auto-generated from first message)
        is_archived: Soft delete flag (default: False)
        created_at: Conversation start timestamp
        updated_at: Last message timestamp
    """

    __tablename__ = "conversations"

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        description="UUID primary key",
    )

    user_id: str = Field(
        index=True,
        nullable=False,
        description="Owner user ID from JWT (enforces multi-tenancy)",
    )

    title: str = Field(
        max_length=255,
        nullable=False,
        description="Conversation title (auto-generated from first message)",
    )

    is_archived: bool = Field(
        default=False,
        nullable=False,
        description="Soft delete flag",
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Conversation start timestamp (UTC)",
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Last activity timestamp (UTC)",
        sa_column_kwargs={"onupdate": datetime.utcnow},
    )

    class Config:
        """SQLModel configuration"""
        json_schema_extra = {
            "example": {
                "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "user_id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Planning groceries and tasks",
                "is_archived": False,
                "created_at": "2026-01-20T10:30:00Z",
                "updated_at": "2026-01-20T11:45:00Z",
            }
        }
```

### 3.2 Message Model

```python
# src/models/database.py (additions continued)

class Message(SQLModel, table=True):
    """
    Message entity for conversation exchanges.

    Stores individual messages in a conversation with role attribution.
    Tool calls are stored for audit trail and replay.

    Attributes:
        id: UUID primary key (auto-generated)
        conversation_id: Parent conversation UUID
        role: Message role (user, assistant, system)
        content: Message text content
        tool_calls: Optional JSONB for tool invocation metadata
        created_at: Message timestamp
    """

    __tablename__ = "messages"

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        description="UUID primary key",
    )

    conversation_id: str = Field(
        index=True,
        nullable=False,
        foreign_key="conversations.id",
        description="Parent conversation UUID",
    )

    role: str = Field(
        max_length=20,
        nullable=False,
        description="Message role: user, assistant, or system",
    )

    content: str = Field(
        nullable=False,
        description="Message text content",
    )

    tool_calls: Optional[dict] = Field(
        default=None,
        sa_column=Column(JSONB),
        description="Tool invocation metadata (for audit trail)",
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
```

---

## 4. Pydantic Schemas (API Contracts)

### 4.1 Request Schemas

```python
# src/models/schemas.py (additions)

from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional


class ConversationCreateRequest(BaseModel):
    """
    Request schema for creating a new conversation.
    Title is optional - auto-generated from first message if not provided.
    """
    title: Optional[str] = Field(
        default=None,
        max_length=255,
        description="Conversation title (optional, auto-generated from first message)",
    )

    model_config = ConfigDict(
        json_schema_extra={"example": {"title": "Project planning chat"}}
    )


class MessageCreateRequest(BaseModel):
    """
    Request schema for sending a message to a conversation.
    Only content is provided - role is always 'user' for client requests.
    """
    content: str = Field(
        min_length=1,
        max_length=10000,
        description="Message content (1-10000 characters)",
    )

    model_config = ConfigDict(
        json_schema_extra={"example": {"content": "Add buy groceries to my todo list"}}
    )
```

### 4.2 Response Schemas

```python
# src/models/schemas.py (additions continued)

class MessageResponse(BaseModel):
    """
    Response schema for a single message.
    """
    id: str = Field(description="Message UUID")
    role: str = Field(description="Message role (user/assistant/system)")
    content: str = Field(description="Message content")
    tool_calls: Optional[dict] = Field(default=None, description="Tool invocation metadata")
    created_at: datetime = Field(description="Message timestamp")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "f1e2d3c4-b5a6-7890-fedc-ba0987654321",
                "role": "assistant",
                "content": "I've added 'Buy groceries' to your todo list!",
                "tool_calls": {
                    "name": "todo_create",
                    "arguments": {"title": "Buy groceries"},
                    "result": {"id": 42, "title": "Buy groceries"}
                },
                "created_at": "2026-01-20T10:31:30Z",
            }
        }
    )


class ConversationResponse(BaseModel):
    """
    Response schema for conversation metadata (without messages).
    """
    id: str = Field(description="Conversation UUID")
    title: str = Field(description="Conversation title")
    is_archived: bool = Field(description="Archive status")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last activity timestamp")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "title": "Planning groceries and tasks",
                "is_archived": False,
                "created_at": "2026-01-20T10:30:00Z",
                "updated_at": "2026-01-20T11:45:00Z",
            }
        }
    )


class ConversationDetailResponse(BaseModel):
    """
    Response schema for conversation with messages.
    Used when loading a specific conversation.
    """
    id: str = Field(description="Conversation UUID")
    title: str = Field(description="Conversation title")
    is_archived: bool = Field(description="Archive status")
    messages: list[MessageResponse] = Field(description="Conversation messages")
    created_at: datetime = Field(description="Creation timestamp")
    updated_at: datetime = Field(description="Last activity timestamp")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "title": "Planning groceries and tasks",
                "is_archived": False,
                "messages": [
                    {
                        "id": "msg-1",
                        "role": "user",
                        "content": "Add groceries to my list",
                        "tool_calls": None,
                        "created_at": "2026-01-20T10:31:00Z",
                    },
                    {
                        "id": "msg-2",
                        "role": "assistant",
                        "content": "Done! I've added 'groceries' to your list.",
                        "tool_calls": {"name": "todo_create", "arguments": {"title": "groceries"}},
                        "created_at": "2026-01-20T10:31:30Z",
                    }
                ],
                "created_at": "2026-01-20T10:30:00Z",
                "updated_at": "2026-01-20T10:31:30Z",
            }
        }
    )


class ConversationListResponse(BaseModel):
    """
    Response schema for listing conversations (without messages).
    """
    conversations: list[ConversationResponse] = Field(description="List of conversations")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "conversations": [
                    {
                        "id": "conv-1",
                        "title": "Project planning",
                        "is_archived": False,
                        "created_at": "2026-01-20T10:30:00Z",
                        "updated_at": "2026-01-20T11:45:00Z",
                    },
                    {
                        "id": "conv-2",
                        "title": "Grocery list",
                        "is_archived": False,
                        "created_at": "2026-01-19T14:00:00Z",
                        "updated_at": "2026-01-19T14:30:00Z",
                    }
                ]
            }
        }
    )


class ChatResponse(BaseModel):
    """
    Response schema for sending a message (includes assistant reply).
    """
    user_message: MessageResponse = Field(description="Saved user message")
    assistant_message: MessageResponse = Field(description="AI assistant response")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "user_message": {
                    "id": "msg-1",
                    "role": "user",
                    "content": "Add groceries to my list",
                    "tool_calls": None,
                    "created_at": "2026-01-20T10:31:00Z",
                },
                "assistant_message": {
                    "id": "msg-2",
                    "role": "assistant",
                    "content": "Done! I've added 'groceries' to your todo list.",
                    "tool_calls": {"name": "todo_create", "arguments": {"title": "groceries"}},
                    "created_at": "2026-01-20T10:31:30Z",
                }
            }
        }
    )
```

---

## 5. Tool Calls Schema (JSONB)

### 5.1 Tool Call Structure

```json
{
  "name": "todo_create",
  "arguments": {
    "title": "Buy groceries",
    "description": null,
    "due_date": "2026-01-21",
    "priority": "medium"
  },
  "result": {
    "success": true,
    "task": {
      "id": 42,
      "title": "Buy groceries",
      "completed": false,
      "created_at": "2026-01-20T10:31:30Z"
    }
  },
  "duration_ms": 45
}
```

### 5.2 Tool Call TypeScript Interface

```typescript
// lib/types/chat.ts

interface ToolCall {
  name: 'todo_create' | 'todo_list' | 'todo_mark_complete' | 'todo_update' | 'todo_delete';
  arguments: Record<string, unknown>;
  result: {
    success: boolean;
    task?: Task;
    tasks?: Task[];
    error?: string;
  };
  duration_ms: number;
}

interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  tool_calls?: ToolCall;
  created_at: string;
}

interface Conversation {
  id: string;
  title: string;
  is_archived: boolean;
  messages?: Message[];
  created_at: string;
  updated_at: string;
}
```

---

## 6. Migration Strategy

### 6.1 Migration Files

```python
# alembic/versions/003_add_conversations_table.py
"""Add conversations table for Phase 3 chat"""

from alembic import op
import sqlalchemy as sa

revision = '003'
down_revision = '002'

def upgrade():
    op.create_table(
        'conversations',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('is_archived', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_conversations_user_id', 'conversations', ['user_id'])
    op.create_index('idx_conversations_user_active', 'conversations', ['user_id', 'is_archived'])
    op.create_index('idx_conversations_updated', 'conversations', ['user_id', 'updated_at'])

def downgrade():
    op.drop_index('idx_conversations_updated')
    op.drop_index('idx_conversations_user_active')
    op.drop_index('idx_conversations_user_id')
    op.drop_table('conversations')
```

```python
# alembic/versions/004_add_messages_table.py
"""Add messages table for Phase 3 chat"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

revision = '004'
down_revision = '003'

def upgrade():
    op.create_table(
        'messages',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('conversation_id', sa.String(), nullable=False),
        sa.Column('role', sa.String(20), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('tool_calls', JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id'], ondelete='CASCADE'),
        sa.CheckConstraint("role IN ('user', 'assistant', 'system')", name='chk_message_role'),
    )
    op.create_index('idx_messages_conversation_id', 'messages', ['conversation_id'])
    op.create_index('idx_messages_conversation_created', 'messages', ['conversation_id', 'created_at'])

def downgrade():
    op.drop_index('idx_messages_conversation_created')
    op.drop_index('idx_messages_conversation_id')
    op.drop_table('messages')
```

### 6.2 Rollback Safety

Both migrations are fully reversible with `downgrade()` functions. No data loss risk as tables are new additions.

---

## 7. Data Validation Rules

| Field | Validation | Error Message |
|-------|------------|---------------|
| `conversation.title` | 1-255 characters | "Title must be 1-255 characters" |
| `message.role` | user/assistant/system | "Invalid message role" |
| `message.content` | 1-10000 characters | "Message must be 1-10000 characters" |
| `conversation.user_id` | Must match JWT | Implicit (enforced by service layer) |

---

## 8. Data Model Compliance

### 8.1 Constitution Check

| Principle | Compliance | Notes |
|-----------|------------|-------|
| I. Zero Breaking Changes | ✅ Pass | New tables only, no modifications |
| II. Architectural Reuse | ✅ Pass | FK to existing users table |
| IV. Security Continuity | ✅ Pass | user_id enforces multi-tenancy |
| VI. Database Compatibility | ✅ Pass | Additive only, reversible migrations |

### 8.2 Backward Compatibility

- Existing `users` table: Unchanged
- Existing `tasks` table: Unchanged
- Existing Phase 2 queries: Unaffected
- New tables can be rolled back without data loss

---

## Summary

This data model provides:
1. **Conversation persistence** with user isolation
2. **Message history** with tool call audit trail
3. **Soft delete** (archiving) for conversations
4. **Proper indexing** for multi-tenant queries
5. **Full rollback capability** via reversible migrations
6. **Constitution compliance** (additive-only changes)
