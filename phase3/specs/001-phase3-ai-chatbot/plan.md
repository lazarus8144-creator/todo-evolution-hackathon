# Implementation Plan: Phase 3 AI-Powered Todo Chatbot

**Branch**: `001-phase3-ai-chatbot` | **Date**: 2026-01-20 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/001-phase3-ai-chatbot/spec.md`

## Summary

Phase 3 introduces an AI-native conversational interface for Todo management using OpenAI Agents SDK with MCP tool integration. Users can create, view, update, complete, and delete tasks through natural language. The implementation maintains 100% backward compatibility with Phase 1 authentication and Phase 2 REST API while adding new chat endpoints and conversation persistence.

---

## Technical Context

**Language/Version**: Python 3.11+ (backend), TypeScript 5 (frontend)
**Primary Dependencies**: FastAPI, SQLModel, OpenAI SDK (backend); Next.js 16, Radix UI (frontend)
**Storage**: PostgreSQL via Neon (additive schema: conversations, messages tables)
**Testing**: pytest (backend), Jest (frontend)
**Target Platform**: Linux server (backend), Modern browsers (frontend)
**Project Type**: Web application (existing Phase 2 structure)
**Performance Goals**: <3s p95 response latency, 100 concurrent users
**Constraints**: Stateless backend, JWT-only auth, additive DB changes only
**Scale/Scope**: 5 MCP tools, 5 new API endpoints, 6 new React components

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Verification |
|-----------|--------|--------------|
| I. Zero Breaking Changes | ✅ PASS | New endpoints only (`/api/v1/chat/*`), no modifications to existing |
| II. Architectural Reuse | ✅ PASS | Reuses `TaskService`, `get_current_user`, `get_db` dependencies |
| III. Stateless Backend | ✅ PASS | Context reconstructed from DB per request, no server sessions |
| IV. Security Continuity | ✅ PASS | JWT gates all endpoints, user_id from JWT only, multi-tenant isolation |
| V. AI-Native Interface | ✅ PASS | MCP tools with typed schemas, transparent tool invocation |
| VI. Database Compatibility | ✅ PASS | Additive tables only (conversations, messages), reversible migrations |
| VII. Test-First Development | ✅ PASS | TDD approach defined in implementation phases |
| VIII. Observability | ✅ PASS | Structured logging for tool invocations, metrics planned |

---

## Project Structure

### Documentation (this feature)

```text
specs/001-phase3-ai-chatbot/
├── spec.md              # Feature specification (created)
├── plan.md              # This file
├── research.md          # Phase 0 research findings (created)
├── data-model.md        # Database schema design (created)
├── quickstart.md        # Implementation quickstart (created)
├── contracts/           # API contracts (created)
│   ├── chat-api.yaml    # OpenAPI specification
│   └── mcp-tools.yaml   # MCP tool definitions
├── checklists/
│   └── requirements.md  # Quality checklist (created)
└── tasks.md             # Implementation tasks (created by /sp.tasks)
```

### Source Code (repository root)

```text
# Phase 2 existing structure (DO NOT MODIFY)
phase2/backend/
├── src/
│   ├── models/database.py     # User, Task models (reuse)
│   ├── models/schemas.py      # Pydantic schemas (extend)
│   ├── services/task_service.py  # TaskService (reuse)
│   ├── services/auth_service.py  # AuthService (reuse)
│   ├── api/v1/tasks.py        # Task endpoints (unchanged)
│   ├── api/v1/auth.py         # Auth endpoints (unchanged)
│   └── api/dependencies.py    # get_current_user, get_db (reuse)
└── tests/

# Phase 3 additions
phase2/backend/
├── alembic/versions/
│   ├── 003_add_conversations_table.py  # New migration
│   └── 004_add_messages_table.py       # New migration
├── src/
│   ├── models/
│   │   └── chat_models.py     # Conversation, Message entities (NEW)
│   ├── services/
│   │   └── chat_service.py    # AI orchestration service (NEW)
│   ├── api/v1/
│   │   └── chat.py            # Chat API router (NEW)
│   └── tools/
│       ├── __init__.py        # (NEW)
│       ├── tool_definitions.py # OpenAI function specs (NEW)
│       └── tool_executor.py   # Tool execution logic (NEW)
└── tests/
    ├── test_chat_service.py   # Service unit tests (NEW)
    ├── test_chat_api.py       # API integration tests (NEW)
    └── test_tools.py          # Tool execution tests (NEW)

phase2/frontend/
├── components/chat/
│   ├── ChatContainer.tsx      # Main chat wrapper (NEW)
│   ├── MessageList.tsx        # Scrollable messages (NEW)
│   ├── MessageBubble.tsx      # Message display (NEW)
│   ├── ChatInput.tsx          # Text input (NEW)
│   ├── ConversationSidebar.tsx # History list (NEW)
│   └── ToolIndicator.tsx      # Loading indicator (NEW)
├── lib/
│   ├── chat-client.ts         # Chat API client (NEW)
│   └── types/chat.ts          # TypeScript interfaces (NEW)
└── app/(dashboard)/chat/
    ├── page.tsx               # Chat page (NEW)
    └── [id]/page.tsx          # Conversation page (NEW)
```

**Structure Decision**: Extend existing Phase 2 web application structure. New files only, no modifications to existing Phase 2 code paths.

---

## Complexity Tracking

> No constitution violations requiring justification.

| Check | Result | Notes |
|-------|--------|-------|
| Max 3 projects | ✅ | Single project (backend + frontend already exist) |
| No premature abstraction | ✅ | Direct service implementation, no repository pattern |
| Minimal dependencies | ✅ | Only adding OpenAI SDK + python-dateutil |

---

## Implementation Phases

### Phase 0: Pre-Implementation Preparation

**Goal**: Validate environment, dependencies, and Phase 2 integration points.

**Tasks**:
1. Verify OpenAI API access and model availability
2. Confirm Phase 2 backend/frontend running correctly
3. Document existing TaskService method signatures
4. Review JWT token structure for user_id extraction

**Deliverables**:
- [x] research.md completed
- [ ] Environment variables documented
- [ ] Integration points mapped

---

### Phase 1: Database Schema Extension

**Goal**: Add conversation persistence tables without breaking existing schema.

**Tasks**:
1. Create Alembic migration `003_add_conversations_table.py`
2. Create Alembic migration `004_add_messages_table.py`
3. Add SQLModel entities (Conversation, Message) to `chat_models.py`
4. Add Pydantic request/response schemas to `schemas.py`
5. Verify migrations are reversible

**Deliverables**:
- [x] data-model.md completed
- [ ] Migration files created
- [ ] Models implemented
- [ ] Schemas implemented
- [ ] Migration test (up + down)

**Constitution Gate**: VI (Database Compatibility) - Must be additive only, reversible.

---

### Phase 2: MCP Tool Layer

**Goal**: Implement OpenAI function calling tools that invoke TaskService.

**Tasks**:
1. Define tool schemas in `tool_definitions.py` matching MCP spec
2. Implement tool executor that routes to TaskService methods
3. Add temporal expression parsing (python-dateutil)
4. Implement disambiguation logic for ambiguous task matches
5. Add confirmation flow for delete operations

**Deliverables**:
- [x] contracts/mcp-tools.yaml completed
- [ ] tool_definitions.py implemented
- [ ] tool_executor.py implemented
- [ ] Unit tests for all 5 tools
- [ ] Temporal parsing tests

**Key Integration**:
```python
# tool_executor.py calls existing TaskService
TaskService.create_task(db, user_id, title, description)  # todo_create
TaskService.get_tasks(db, user_id, filters)                # todo_list
TaskService.update_task(db, user_id, task_id, completed=True)  # todo_mark_complete
TaskService.update_task(db, user_id, task_id, **updates)   # todo_update
TaskService.delete_task(db, user_id, task_id)              # todo_delete
```

---

### Phase 3: Chat Service Implementation

**Goal**: Create service layer that orchestrates OpenAI + tools + persistence.

**Tasks**:
1. Implement `ChatService` class with async methods
2. Add conversation context reconstruction from DB
3. Implement context window management (token truncation)
4. Add tool call execution and result formatting
5. Implement graceful degradation (keyword fallback)
6. Add structured logging for observability

**Deliverables**:
- [ ] chat_service.py implemented
- [ ] Context window management
- [ ] Fallback mode implementation
- [ ] Unit tests with mocked OpenAI
- [ ] Integration tests with real OpenAI (marked slow)

**Stateless Compliance**:
```python
async def process_message(conversation_id, content, user_id, db):
    # 1. Reconstruct context from DB (stateless)
    history = load_messages(db, conversation_id, limit=50)

    # 2. Process with OpenAI (stateless API call)
    response = await openai.chat.completions.create(...)

    # 3. Execute tools with user_id from JWT (security)
    tool_result = execute_tool(tool_name, args, user_id, db)

    # 4. Persist result to DB (stateless)
    save_message(db, conversation_id, response)

    return response
```

---

### Phase 4: Chat API Endpoints

**Goal**: Expose chat functionality via REST API under `/api/v1/chat/`.

**Tasks**:
1. Create `chat.py` FastAPI router
2. Implement POST `/chat/conversations` (create)
3. Implement GET `/chat/conversations` (list)
4. Implement GET `/chat/conversations/{id}` (get with messages)
5. Implement POST `/chat/conversations/{id}/messages` (send message)
6. Implement DELETE `/chat/conversations/{id}` (archive)
7. Register router in main app

**Deliverables**:
- [x] contracts/chat-api.yaml completed
- [ ] chat.py router implemented
- [ ] All 5 endpoints working
- [ ] JWT authentication enforced
- [ ] User isolation verified
- [ ] API integration tests

**Security Enforcement**:
```python
@router.post("/chat/conversations/{id}/messages")
async def send_message(
    id: str,
    data: MessageCreateRequest,
    user_id: str = Depends(get_current_user),  # JWT auth
    db: Session = Depends(get_db)
):
    # Verify conversation belongs to user
    conversation = get_conversation(db, id, user_id)  # user_id filter
    # ...
```

---

### Phase 5: Frontend Chat Components

**Goal**: Build chat UI using existing Radix UI patterns.

**Tasks**:
1. Create `ChatContainer.tsx` - main layout
2. Create `MessageList.tsx` - scrollable message display
3. Create `MessageBubble.tsx` - user/assistant message styling
4. Create `ChatInput.tsx` - text input with send
5. Create `ConversationSidebar.tsx` - conversation history
6. Create `ToolIndicator.tsx` - loading state for tool execution

**Deliverables**:
- [ ] All 6 components implemented
- [ ] Consistent with existing UI (Radix, Tailwind)
- [ ] Keyboard navigation support
- [ ] Loading states
- [ ] Error handling UI

---

### Phase 6: Frontend Integration

**Goal**: Connect chat UI to backend API.

**Tasks**:
1. Create `chat-client.ts` API client (extends existing pattern)
2. Create TypeScript types in `types/chat.ts`
3. Create `/chat` page with conversation list
4. Create `/chat/[id]` page with message view
5. Add chat link to dashboard navigation
6. Implement optimistic UI updates

**Deliverables**:
- [ ] Chat client implemented
- [ ] Types defined
- [ ] Pages created
- [ ] Navigation updated
- [ ] End-to-end flow working

---

### Phase 7: Error Handling & Graceful Degradation

**Goal**: Implement robust error handling and fallback mode.

**Tasks**:
1. Add error boundary in chat components
2. Implement retry logic for transient failures
3. Implement keyword-based fallback when AI unavailable
4. Add user-friendly error messages
5. Add rate limiting handling

**Deliverables**:
- [ ] Error boundary implemented
- [ ] Retry logic working
- [ ] Fallback mode functional
- [ ] Error messages mapped
- [ ] Rate limit handling tested

**Fallback Keywords**:
```python
FALLBACK_PATTERNS = {
    "add|create|new|remind": "todo_create",
    "show|list|view|what": "todo_list",
    "done|complete|finish|check": "todo_mark_complete",
    "change|update|modify|rename|push": "todo_update",
    "delete|remove|cancel|clear": "todo_delete",
}
```

---

### Phase 8: Logging & Observability

**Goal**: Add structured logging for debugging and audit trail.

**Tasks**:
1. Add structured logging to ChatService
2. Log tool invocations (name, args, result, duration)
3. Add request/response logging middleware
4. Implement token usage tracking
5. Add metrics for latency monitoring

**Deliverables**:
- [ ] Structured logging implemented
- [ ] Tool invocation audit trail
- [ ] Token usage tracking
- [ ] Latency metrics

**Log Format**:
```json
{
  "timestamp": "2026-01-20T10:31:30Z",
  "level": "INFO",
  "event": "tool_invocation",
  "conversation_id": "uuid",
  "user_id": "uuid",
  "tool": "todo_create",
  "args": {"title": "Buy groceries"},
  "result": {"success": true, "task_id": 42},
  "duration_ms": 45
}
```

---

### Phase 9: Testing

**Goal**: Comprehensive test coverage following TDD principles.

**Backend Tests**:
1. Unit tests for ChatService (mocked OpenAI)
2. Unit tests for tool executor
3. Unit tests for temporal parsing
4. Integration tests for chat API endpoints
5. Contract tests for MCP tools
6. Security tests for user isolation

**Frontend Tests**:
1. Component tests for chat UI
2. Integration tests for chat client
3. E2E tests for complete chat flow

**Deliverables**:
- [ ] >80% backend code coverage
- [ ] All API endpoints tested
- [ ] Security tests passing
- [ ] E2E chat flow tested

---

### Phase 10: Documentation

**Goal**: Update documentation for Phase 3 features.

**Tasks**:
1. Update backend README with chat API
2. Update frontend README with chat components
3. Add API documentation (OpenAPI)
4. Create user guide for chat feature
5. Update CLAUDE.md with new technologies

**Deliverables**:
- [ ] Backend README updated
- [ ] Frontend README updated
- [ ] API docs generated
- [ ] User guide created

---

## Risk Mitigation

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| OpenAI rate limits | Medium | Exponential backoff, request queuing |
| AI hallucination | Medium | Confirmation for destructive ops, disambiguation |
| Response latency | Medium | Streaming responses, optimistic UI |
| Token cost overruns | Medium | Usage monitoring, alerts, context truncation |
| Context window exceeded | Low | Intelligent truncation, summarization |

---

## Success Criteria Mapping

| Success Criterion | Implementation Phase | Verification |
|-------------------|---------------------|--------------|
| SC-001: Create task <10s | Phase 4, 5, 6 | E2E test timing |
| SC-002: 90% intent accuracy | Phase 2, 3 | NLP pattern tests |
| SC-003: <3s p95 latency | Phase 3, 8 | Load test |
| SC-004: Full CRUD via chat | Phase 2, 3, 4 | Integration tests |
| SC-005: Conversation persistence | Phase 1, 4, 6 | E2E test |
| SC-006: Zero data leakage | Phase 4 | Security tests |
| SC-007: Backward compatibility | All | Existing Phase 2 tests pass |
| SC-008: Graceful degradation | Phase 7 | Fallback mode test |
| SC-009: 100 concurrent users | Phase 3, 4 | Load test |
| SC-010: >80% usability rating | Phase 5, 6 | User testing |

---

## Dependencies

### Backend New Dependencies

```toml
# pyproject.toml additions
[project.dependencies]
openai = "^1.0.0"        # OpenAI SDK for AI inference
python-dateutil = "^2.8" # Temporal expression parsing
```

### Frontend New Dependencies

```json
// package.json additions
{
  "dependencies": {
    "@radix-ui/react-scroll-area": "^1.0.0"
  }
}
```

---

## Next Steps

1. Run `/sp.tasks` to generate detailed implementation tasks
2. Begin Phase 1 (Database Schema Extension) with TDD
3. Create ADRs for significant decisions as they arise

---

## Architectural Decisions Identified

The following decisions may warrant ADRs during implementation:

1. **OpenAI vs Alternative AI Providers** - Long-term implications for vendor lock-in
2. **Conversation Storage Strategy** - Full message storage vs summarization
3. **Fallback Mode Implementation** - Keyword matching vs simpler error response

📋 Suggest running `/sp.adr` if any of these require formal documentation.
