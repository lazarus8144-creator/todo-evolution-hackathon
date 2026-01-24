# Phase 0 Research: AI-Powered Todo Chatbot

**Feature Branch**: `001-phase3-ai-chatbot`
**Date**: 2026-01-20
**Spec Reference**: [spec.md](./spec.md)

## Executive Summary

This document captures research findings for implementing an AI-native conversational interface for the Todo application. The research validates architectural decisions, identifies integration patterns with existing Phase 1/2 components, and recommends specific technologies for Phase 3 implementation.

---

## 1. Existing Codebase Analysis

### 1.1 Phase 2 Backend Architecture

**Location**: `/phase2/backend/`

**Stack**:
- **Framework**: FastAPI (async Python web framework)
- **ORM**: SQLModel (Pydantic + SQLAlchemy hybrid)
- **Database**: PostgreSQL via Neon (serverless)
- **Auth**: JWT with jose library, bcrypt for passwords

**Key Components**:

| Component | Location | Purpose |
|-----------|----------|---------|
| Task Model | `src/models/database.py:99-172` | SQLModel entity with user_id for multi-tenancy |
| TaskService | `src/services/task_service.py:16-320` | CRUD business logic with validation |
| Task API | `src/api/v1/tasks.py` | RESTful endpoints under `/api/v1/tasks` |
| Auth Dependency | `src/api/dependencies.py:50-105` | JWT validation via `get_current_user` |
| AuthService | `src/services/auth_service.py` | Signup/login with bcrypt + JWT |

**Database Schema (Existing)**:
```sql
-- users table
id: UUID (PK)
email: VARCHAR(255) UNIQUE
password_hash: VARCHAR(255)
name: VARCHAR(255) NULLABLE
is_active: BOOLEAN DEFAULT TRUE
created_at: TIMESTAMP
updated_at: TIMESTAMP

-- tasks table
id: SERIAL (PK)
user_id: VARCHAR (FK → users.id, indexed)
title: VARCHAR(500) NOT NULL
description: VARCHAR(2000) NULLABLE
completed: BOOLEAN DEFAULT FALSE
created_at: TIMESTAMP
updated_at: TIMESTAMP
```

**JWT Structure** (from `auth_service.py:76-82`):
```json
{
  "sub": "<user_id>",
  "exp": "<expiration_timestamp>",
  "iat": "<issued_at_timestamp>",
  "type": "access"
}
```

### 1.2 Phase 2 Frontend Architecture

**Location**: `/phase2/frontend/`

**Stack**:
- **Framework**: Next.js 16.1.1 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS 4
- **UI Components**: Radix UI primitives
- **Form Handling**: React Hook Form + Zod validation
- **Auth Client**: Better Auth with localStorage token

**Key Components**:

| Component | Location | Purpose |
|-----------|----------|---------|
| API Client | `lib/api-client.ts` | Fetch wrapper with JWT auto-attach |
| Auth Client | `lib/auth-client.ts` | Token storage/retrieval |
| Task Types | `lib/types/task.ts` | TypeScript interfaces |
| Dashboard Layout | `app/(dashboard)/layout.tsx` | Protected route wrapper |

### 1.3 Authentication Flow

```
1. User logs in → POST /api/v1/auth/login
2. Backend validates credentials, returns JWT
3. Frontend stores JWT in localStorage via auth-client
4. API Client auto-attaches JWT to Authorization header
5. Backend get_current_user dependency validates JWT, extracts user_id
6. Services filter all queries by user_id
```

---

## 2. Technology Research

### 2.1 OpenAI Agents SDK

**Recommendation**: Use OpenAI Agents SDK for conversational AI with function calling

**Rationale**:
- Native support for function/tool calling (maps to MCP tools)
- Streaming support for real-time responses
- Well-documented Python SDK
- Compatible with FastAPI async patterns

**Integration Pattern**:
```python
from openai import AsyncOpenAI

client = AsyncOpenAI(api_key=settings.openai_api_key)

# Define tools matching MCP spec
tools = [
    {
        "type": "function",
        "function": {
            "name": "todo_create",
            "description": "Create a new todo task",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "due_date": {"type": "string", "format": "date"},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"]}
                },
                "required": ["title"]
            }
        }
    }
]

response = await client.chat.completions.create(
    model="gpt-4o",
    messages=conversation_history,
    tools=tools,
    tool_choice="auto"
)
```

### 2.2 MCP (Model Context Protocol) Mapping

**Approach**: Map MCP tool specifications to OpenAI function calling format

| MCP Tool | OpenAI Function | Backend Integration |
|----------|-----------------|---------------------|
| `todo.create` | `todo_create` | `TaskService.create_task()` |
| `todo.list` | `todo_list` | `TaskService.get_tasks()` |
| `todo.mark_complete` | `todo_mark_complete` | `TaskService.update_task(completed=True)` |
| `todo.update` | `todo_update` | `TaskService.update_task()` |
| `todo.delete` | `todo_delete` | `TaskService.delete_task()` |

### 2.3 Conversation Persistence

**Database Extension** (additive only per Constitution):

```sql
-- New table: conversations
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR NOT NULL REFERENCES users(id),
    title VARCHAR(255) NOT NULL,
    is_archived BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_conversations_user_id ON conversations(user_id);

-- New table: messages
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    tool_calls JSONB,  -- Store tool invocation metadata
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
```

### 2.4 ChatKit UI Options

**Options Evaluated**:

| Option | Pros | Cons | Decision |
|--------|------|------|----------|
| Custom components | Full control, matches existing Radix style | More development time | **Selected** |
| ai-chatkit npm | Pre-built, fast integration | May not match design system | Rejected |
| stream-chat-react | Full-featured | Overkill, vendor lock-in | Rejected |

**Recommendation**: Build custom chat components using existing Radix UI patterns for consistency with Phase 2 UI.

**Component Structure**:
```
components/chat/
├── ChatContainer.tsx       # Main chat wrapper
├── MessageList.tsx         # Scrollable message display
├── MessageBubble.tsx       # Individual message (user/assistant)
├── ChatInput.tsx           # Text input with send button
├── ConversationSidebar.tsx # Conversation history list
├── ToolIndicator.tsx       # Loading state for tool calls
└── ErrorDisplay.tsx        # Error messages with retry
```

---

## 3. Integration Architecture

### 3.1 New API Endpoints

All new endpoints under `/api/v1/chat/` namespace to avoid conflicts:

```
POST   /api/v1/chat/conversations          # Create conversation
GET    /api/v1/chat/conversations          # List user's conversations
GET    /api/v1/chat/conversations/{id}     # Get conversation with messages
POST   /api/v1/chat/conversations/{id}/messages  # Send message, get AI response
DELETE /api/v1/chat/conversations/{id}     # Archive conversation
```

### 3.2 Request/Response Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│ Frontend (Next.js)                                                       │
│ ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐       │
│ │ ChatInput       │───▶│ ChatService     │───▶│ API Client      │       │
│ └─────────────────┘    └─────────────────┘    └─────────────────┘       │
└─────────────────────────────────────────────────────────────────────────┘
                                                         │
                                                         │ POST /api/v1/chat/conversations/{id}/messages
                                                         │ Authorization: Bearer <jwt>
                                                         ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ Backend (FastAPI)                                                        │
│ ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐       │
│ │ Chat Router     │───▶│ get_current_user│───▶│ ChatService     │       │
│ │ (new)           │    │ (reuse Phase 2) │    │ (new)           │       │
│ └─────────────────┘    └─────────────────┘    └─────────────────┘       │
│                                                         │               │
│                        ┌────────────────────────────────┤               │
│                        │                                │               │
│                        ▼                                ▼               │
│ ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐       │
│ │ ConversationRepo│    │ OpenAI Client   │    │ TaskService     │       │
│ │ (new)           │    │ (new)           │    │ (reuse Phase 2) │       │
│ └─────────────────┘    └─────────────────┘    └─────────────────┘       │
└─────────────────────────────────────────────────────────────────────────┘
                                                         │
                                                         ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ Database (Neon PostgreSQL)                                               │
│ ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐       │
│ │ conversations   │    │ messages        │    │ tasks           │       │
│ │ (new table)     │    │ (new table)     │    │ (existing)      │       │
│ └─────────────────┘    └─────────────────┘    └─────────────────┘       │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.3 Service Layer Integration

```python
# chat_service.py - New service that orchestrates AI + existing services

class ChatService:
    def __init__(self, db: Session, user_id: str):
        self.db = db
        self.user_id = user_id
        self.openai_client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def process_message(self, conversation_id: UUID, content: str) -> Message:
        # 1. Load conversation history from DB
        # 2. Send to OpenAI with tools
        # 3. If tool_call in response, execute via TaskService
        # 4. Save user message + assistant response to DB
        # 5. Return assistant message
```

---

## 4. Stateless Design Compliance

### 4.1 Context Reconstruction Pattern

Per Constitution Principle III (Stateless Backend Design):

```python
async def process_message(
    conversation_id: UUID,
    user_message: str,
    db: Session,
    user_id: str  # From JWT
) -> AssistantResponse:
    """
    Each request reconstructs full context from database.
    No server-side session state.
    """
    # Load last N messages from DB (context window)
    messages = db.exec(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(50)
    ).all()

    # Build OpenAI messages array
    openai_messages = build_messages_from_history(messages, user_message)

    # Process with OpenAI (stateless call)
    response = await openai_client.chat.completions.create(...)

    # Persist new messages
    save_messages(db, conversation_id, user_message, response)

    return response
```

### 4.2 Token/Context Management

```python
def build_context_window(messages: list[Message], max_tokens: int = 8000) -> list[dict]:
    """
    Truncate history to fit context window while preserving:
    1. System prompt (always included)
    2. Most recent 10 exchanges
    3. Fill remaining with older messages
    """
    system_prompt = get_system_prompt(user_context)

    # Estimate tokens (rough: 4 chars ≈ 1 token)
    total_tokens = len(system_prompt) // 4

    result = [{"role": "system", "content": system_prompt}]

    # Add messages from newest to oldest until limit
    for msg in reversed(messages):
        msg_tokens = len(msg.content) // 4
        if total_tokens + msg_tokens > max_tokens:
            break
        result.insert(1, {"role": msg.role, "content": msg.content})
        total_tokens += msg_tokens

    return result
```

---

## 5. Security Architecture

### 5.1 Multi-Tenant Isolation

Per Constitution Principle IV (Security Continuity):

```python
# All chat queries MUST filter by user_id

def get_conversation(db: Session, conversation_id: UUID, user_id: str) -> Conversation:
    """Enforce user isolation on conversation access."""
    conversation = db.exec(
        select(Conversation)
        .where(Conversation.id == conversation_id)
        .where(Conversation.user_id == user_id)  # CRITICAL
    ).first()

    if not conversation:
        raise NotFoundError("Conversation not found")

    return conversation
```

### 5.2 Tool Authorization

```python
async def execute_tool(
    tool_name: str,
    args: dict,
    user_id: str,  # From JWT, never from AI
    db: Session
) -> ToolResult:
    """
    Execute MCP tool with enforced user context.
    user_id comes from JWT, not from AI parameters.
    """
    # Never trust user_id from tool arguments
    if "user_id" in args:
        del args["user_id"]  # Ignore any AI-provided user_id

    # Execute with JWT-validated user_id
    if tool_name == "todo_create":
        task = TaskService.create_task(
            db=db,
            user_id=user_id,  # From JWT
            title=args["title"],
            description=args.get("description"),
        )
        return ToolResult(success=True, data=task)
```

---

## 6. Error Handling Strategy

### 6.1 Error Categories

| Category | HTTP Code | User Message | System Action |
|----------|-----------|--------------|---------------|
| Auth | 401 | "Please log in again" | Redirect to login |
| Authorization | 403 | "I can only access your tasks" | Log security event |
| Validation | 400 | Specific field errors | Return details |
| AI Service | 503 | "I'm in simplified mode" | Fall back to keyword matching |
| Database | 500 | "Technical issue, try again" | Log error, alert |

### 6.2 Graceful Degradation

```python
async def process_with_fallback(message: str, user_id: str, db: Session):
    """
    Try AI processing, fall back to keyword matching if unavailable.
    """
    try:
        return await process_with_ai(message, user_id, db)
    except OpenAIError as e:
        logger.warning(f"AI service unavailable: {e}")
        return process_with_keywords(message, user_id, db)

def process_with_keywords(message: str, user_id: str, db: Session):
    """
    Simple keyword-based intent detection fallback.
    """
    lower = message.lower()

    if any(kw in lower for kw in ["add", "create", "new", "remind"]):
        # Extract title after keyword
        title = extract_title_after_keyword(message)
        return create_task_fallback(title, user_id, db)

    if any(kw in lower for kw in ["show", "list", "what", "view"]):
        return list_tasks_fallback(user_id, db)

    # ... other intents

    return FallbackResponse(
        message="I'm in simplified mode. Try: 'add [task]' or 'list tasks'"
    )
```

---

## 7. Dependencies (New for Phase 3)

### 7.1 Backend Dependencies

```toml
# pyproject.toml additions
[project.dependencies]
openai = "^1.0.0"        # OpenAI SDK for AI inference
python-dateutil = "^2.8" # Temporal expression parsing
```

### 7.2 Frontend Dependencies

```json
// package.json additions
{
  "dependencies": {
    "@radix-ui/react-scroll-area": "^1.0.0"  // For message list scrolling
  }
}
```

---

## 8. Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| OpenAI API rate limits | Medium | High | Implement rate limiting, queue requests |
| AI hallucination (wrong task) | Medium | Medium | Confirmation for destructive ops, disambiguation |
| Context window exceeded | Low | Medium | Intelligent truncation, summarization |
| Cost overruns (API usage) | Medium | Medium | Token monitoring, usage alerts |
| Response latency (>3s) | Medium | Low | Streaming responses, optimistic UI |

---

## 9. Research Conclusions

### 9.1 Confirmed Approaches

1. **OpenAI Agents SDK** with function calling for tool execution
2. **PostgreSQL additive schema** for conversations/messages (no breaking changes)
3. **Custom chat components** built on existing Radix UI patterns
4. **Stateless context reconstruction** from database per request
5. **Keyword-based fallback** when AI service unavailable

### 9.2 Architecture Validation

All proposed designs comply with Constitution principles:
- ✅ Zero Breaking Changes: New tables and endpoints only
- ✅ Architectural Reuse: Uses existing TaskService, get_current_user, auth flow
- ✅ Stateless Backend: No server-side session state
- ✅ Security Continuity: JWT gates all endpoints, user isolation enforced
- ✅ Database Compatibility: Additive schema only

### 9.3 Ready for Phase 1 Design

Research complete. Proceed to Phase 1 (Data Model & Contracts).
