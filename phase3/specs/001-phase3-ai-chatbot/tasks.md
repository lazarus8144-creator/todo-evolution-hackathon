# Tasks: Phase 3 AI-Powered Todo Chatbot

**Input**: Design documents from `/specs/001-phase3-ai-chatbot/`
**Prerequisites**: plan.md (complete), spec.md (complete), research.md (complete), data-model.md (complete), contracts/ (complete)

**Tests**: Tests included in this task list as the spec requires comprehensive testing including integration tests, security tests, and performance tests.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Overview

- **Total Tasks**: 65
- **Dependencies**: Phase 1 (Better Auth - Complete), Phase 2 (Todo CRUD API - Complete)
- **User Stories**: 6 (from spec.md priorities P1-P3)

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

Based on plan.md structure:
- **Backend**: `phase2/backend/src/`
- **Frontend**: `phase2/frontend/`
- **Tests**: `phase2/backend/tests/`
- **Migrations**: `phase2/backend/alembic/versions/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, dependencies, and configuration

- [ ] T001 Verify Phase 2 backend and frontend are functional (run existing tests)
- [ ] T002 [P] Add OpenAI SDK dependency to phase2/backend/pyproject.toml (`openai>=1.0.0`)
- [ ] T003 [P] Add python-dateutil dependency to phase2/backend/pyproject.toml
- [ ] T004 [P] Add @radix-ui/react-scroll-area dependency to phase2/frontend/package.json
- [ ] T005 [P] Configure OPENAI_API_KEY environment variable in phase2/backend/.env.example
- [ ] T006 [P] Configure OPENAI_MODEL environment variable in phase2/backend/.env.example
- [ ] T007 Create phase2/backend/src/core/ai_config.py with OpenAI settings and constants
- [ ] T008 Update phase2/backend/src/config.py to include Phase 3 settings

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Database schema and core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database Schema

- [ ] T009 Create Alembic migration 003_add_conversations_table in phase2/backend/alembic/versions/003_add_conversations_table.py
- [ ] T010 Create Alembic migration 004_add_messages_table in phase2/backend/alembic/versions/004_add_messages_table.py (depends on T009)
- [ ] T011 Create Conversation SQLModel entity in phase2/backend/src/models/chat_models.py
- [ ] T012 Create Message SQLModel entity in phase2/backend/src/models/chat_models.py
- [ ] T013 Create Pydantic schemas for chat API in phase2/backend/src/models/schemas.py (ConversationCreateRequest, MessageCreateRequest, ConversationResponse, MessageResponse, ChatResponse)
- [ ] T014 Apply migrations to development database and verify table structure
- [ ] T015 Write rollback migration scripts for disaster recovery

### MCP Tool Infrastructure

- [ ] T016 Create phase2/backend/src/tools/__init__.py with tool registry class
- [ ] T017 Create phase2/backend/src/tools/tool_definitions.py with OpenAI function calling definitions for 5 tools
- [ ] T018 Create phase2/backend/src/tools/tool_executor.py with base tool execution framework
- [ ] T019 [P] Implement todo_create tool in phase2/backend/src/tools/todo_create.py
- [ ] T020 [P] Implement todo_list tool in phase2/backend/src/tools/todo_list.py
- [ ] T021 [P] Implement todo_mark_complete tool in phase2/backend/src/tools/todo_complete.py
- [ ] T022 [P] Implement todo_update tool in phase2/backend/src/tools/todo_update.py
- [ ] T023 [P] Implement todo_delete tool (with confirmation) in phase2/backend/src/tools/todo_delete.py
- [ ] T024 Create phase2/backend/tests/test_tools.py with unit tests for all 5 MCP tools

### AI Agent Infrastructure

- [ ] T025 Create phase2/backend/src/core/prompts.py with system prompt template
- [ ] T026 Create phase2/backend/src/services/ai_agent.py with OpenAI client and tool calling loop
- [ ] T027 Implement context window management (token truncation) in ai_agent.py
- [ ] T028 Implement retry logic with exponential backoff for OpenAI API in ai_agent.py
- [ ] T029 Create phase2/backend/tests/test_ai_agent.py with mocked OpenAI API tests

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Create Task via Natural Language (Priority: P1) 🎯 MVP

**Goal**: Users can create tasks by describing them in natural language via chat interface

**Independent Test**: Send "Add buy groceries to my list" → Verify task appears in database and REST API

**From spec.md**:
- US1: Create Task via Natural Language (P1)
- Acceptance: "Add 'Buy groceries' to my todo list" → Task created with title "Buy groceries"

### Tests for User Story 1

- [ ] T030 [P] [US1] Contract test for POST /api/v1/chat/conversations in phase2/backend/tests/test_chat_api.py
- [ ] T031 [P] [US1] Contract test for POST /api/v1/chat/conversations/{id}/messages in phase2/backend/tests/test_chat_api.py
- [ ] T032 [P] [US1] Integration test: Create task via chat in phase2/backend/tests/integration/test_chat_create_task.py

### Implementation for User Story 1

- [ ] T033 [US1] Create ChatService class in phase2/backend/src/services/chat_service.py
- [ ] T034 [US1] Implement create_conversation method in ChatService
- [ ] T035 [US1] Implement process_message method in ChatService (core AI orchestration)
- [ ] T036 [US1] Create Chat API router in phase2/backend/src/api/v1/chat.py
- [ ] T037 [US1] Implement POST /api/v1/chat/conversations endpoint
- [ ] T038 [US1] Implement POST /api/v1/chat/conversations/{id}/messages endpoint
- [ ] T039 [US1] Register chat router in phase2/backend/src/main.py
- [ ] T040 [US1] Implement auto-title generation from first message

**Checkpoint**: User Story 1 complete - users can create tasks via chat

---

## Phase 4: User Story 2 - List/Query Tasks via Natural Language (Priority: P1)

**Goal**: Users can view their tasks by asking questions in natural language

**Independent Test**: Send "Show me all my tasks" → Verify AI response lists tasks correctly

**From spec.md**:
- US2: List/Query Tasks via Natural Language (P1)
- Acceptance: "Show me all my tasks" → AI responds with formatted task list

### Tests for User Story 2

- [ ] T041 [P] [US2] Integration test: List tasks via chat in phase2/backend/tests/integration/test_chat_list_tasks.py
- [ ] T042 [P] [US2] Integration test: Filter tasks by date range via chat

### Implementation for User Story 2

- [ ] T043 [US2] Enhance todo_list tool with date range parsing in phase2/backend/src/tools/todo_list.py
- [ ] T044 [US2] Implement temporal expression parsing (tomorrow, next week, etc.) in phase2/backend/src/services/date_parser.py
- [ ] T045 [US2] Add task formatting utilities for AI responses in phase2/backend/src/services/formatters.py

**Checkpoint**: User Story 2 complete - users can list/query tasks via chat

---

## Phase 5: User Story 3 - Mark Task Complete via Natural Language (Priority: P2)

**Goal**: Users can mark tasks as done by telling the AI

**Independent Test**: Send "Mark 'Buy groceries' as done" → Verify task status changes to completed

**From spec.md**:
- US3: Mark Task Complete via Natural Language (P2)
- Acceptance: "Mark 'Buy groceries' as done" → Task marked complete with confirmation

### Tests for User Story 3

- [ ] T046 [P] [US3] Integration test: Complete task via chat in phase2/backend/tests/integration/test_chat_complete_task.py
- [ ] T047 [P] [US3] Integration test: Disambiguation when multiple tasks match

### Implementation for User Story 3

- [ ] T048 [US3] Implement fuzzy title matching for task completion in todo_complete.py
- [ ] T049 [US3] Implement disambiguation flow when multiple tasks match
- [ ] T050 [US3] Test idempotency (completing already-completed task)

**Checkpoint**: User Story 3 complete - users can complete tasks via chat

---

## Phase 6: User Story 4 - Update/Modify Task via Natural Language (Priority: P2)

**Goal**: Users can modify task details by describing changes in natural language

**Independent Test**: Send "Change the deadline for 'Phase 3 spec' to next Monday" → Verify due_date updated

**From spec.md**:
- US4: Update/Modify Task via Natural Language (P2)
- Acceptance: "Change the deadline for 'Phase 3 spec' to next Monday" → Due date updated

### Tests for User Story 4

- [ ] T051 [P] [US4] Integration test: Update task via chat in phase2/backend/tests/integration/test_chat_update_task.py

### Implementation for User Story 4

- [ ] T052 [US4] Enhance todo_update tool with relative date support
- [ ] T053 [US4] Implement partial update logging (before/after values)

**Checkpoint**: User Story 4 complete - users can update tasks via chat

---

## Phase 7: User Story 5 - Delete Task via Natural Language (Priority: P3)

**Goal**: Users can delete tasks by telling the AI (with confirmation)

**Independent Test**: Send "Delete 'Old task'" → AI asks for confirmation → Confirm → Task removed

**From spec.md**:
- US5: Delete Task via Natural Language (P3)
- Acceptance: Delete requires confirmation before execution

### Tests for User Story 5

- [ ] T054 [P] [US5] Integration test: Delete task with confirmation flow in phase2/backend/tests/integration/test_chat_delete_task.py
- [ ] T055 [P] [US5] Integration test: Bulk delete completed tasks

### Implementation for User Story 5

- [ ] T056 [US5] Implement confirmation workflow in ChatService
- [ ] T057 [US5] Implement bulk delete (delete all completed) with preview count
- [ ] T058 [US5] Add audit logging for all deletions

**Checkpoint**: User Story 5 complete - users can delete tasks via chat

---

## Phase 8: User Story 6 - Resume Previous Conversation (Priority: P3)

**Goal**: Users can resume previous conversations with context preserved

**Independent Test**: Create conversation → Close browser → Return → Load conversation → Context preserved

**From spec.md**:
- US6: Resume Previous Conversation (P3)
- Acceptance: Previous messages displayed, AI can reference previous context

### Tests for User Story 6

- [ ] T059 [P] [US6] Contract test for GET /api/v1/chat/conversations in phase2/backend/tests/test_chat_api.py
- [ ] T060 [P] [US6] Contract test for GET /api/v1/chat/conversations/{id} (with messages)
- [ ] T061 [P] [US6] Integration test: Resume conversation with preserved context

### Implementation for User Story 6

- [ ] T062 [US6] Implement GET /api/v1/chat/conversations (list user's conversations)
- [ ] T063 [US6] Implement GET /api/v1/chat/conversations/{id}/messages (get message history)
- [ ] T064 [US6] Implement DELETE /api/v1/chat/conversations/{id} (archive conversation)
- [ ] T065 [US6] Add pagination support for conversation list (limit, offset, include_archived)

**Checkpoint**: User Story 6 complete - conversation persistence working

---

## Phase 9: Frontend Chat UI

**Purpose**: Build chat interface using existing Radix UI patterns

### Chat Components

- [ ] T066 [P] Create phase2/frontend/lib/types/chat.ts with TypeScript interfaces
- [ ] T067 [P] Create phase2/frontend/lib/chat-client.ts API client for chat endpoints
- [ ] T068 Create phase2/frontend/components/chat/ChatContainer.tsx (main wrapper)
- [ ] T069 [P] Create phase2/frontend/components/chat/MessageList.tsx (scrollable messages)
- [ ] T070 [P] Create phase2/frontend/components/chat/MessageBubble.tsx (user/assistant styling)
- [ ] T071 [P] Create phase2/frontend/components/chat/ChatInput.tsx (text input with send)
- [ ] T072 Create phase2/frontend/components/chat/ConversationSidebar.tsx (history list)
- [ ] T073 Create phase2/frontend/components/chat/ToolIndicator.tsx (loading state for tools)

### Frontend Routing

- [ ] T074 Create phase2/frontend/app/(dashboard)/chat/page.tsx (main chat page)
- [ ] T075 Create phase2/frontend/app/(dashboard)/chat/[id]/page.tsx (conversation page)
- [ ] T076 Add "Chat" link to dashboard navigation header
- [ ] T077 Implement protected route for /chat (redirect to /login if unauthenticated)
- [ ] T078 Implement optimistic UI updates for message sending

**Checkpoint**: Frontend chat UI complete

---

## Phase 10: Error Handling & Graceful Degradation

**Purpose**: Robust error handling and fallback mode

- [ ] T079 Implement keyword-based fallback when AI unavailable in phase2/backend/src/services/fallback_service.py
- [ ] T080 Implement rate limit handling with exponential backoff
- [ ] T081 Implement user-friendly error messages for all failure scenarios
- [ ] T082 Add error boundary in frontend chat components
- [ ] T083 Implement retry logic in frontend chat-client.ts

---

## Phase 11: Logging, Monitoring & Health Checks

**Purpose**: Observability and debugging infrastructure

- [ ] T084 Create structured logger utility in phase2/backend/src/utils/logger.py
- [ ] T085 Add logging to ChatService (API calls, tool executions, errors)
- [ ] T086 Add logging to AI agent (token usage, latency, tool calls)
- [ ] T087 Implement GET /api/v1/health endpoint with chat status in phase2/backend/src/api/v1/health.py
- [ ] T088 Implement GET /api/v1/debug/mcp-tools endpoint (dev only)
- [ ] T089 Create phase2/backend/tests/test_health.py

---

## Phase 12: Security & Performance Testing

**Purpose**: Comprehensive security verification and performance validation

- [ ] T090 Security test: User A cannot access User B's conversations
- [ ] T091 Security test: User A cannot modify User B's tasks via chat
- [ ] T092 Security test: Invalid JWT rejected at all chat endpoints
- [ ] T093 Performance test: Send message endpoint < 3s (P95)
- [ ] T094 Performance test: List conversations endpoint < 200ms
- [ ] T095 Create phase2/backend/tests/integration/test_user_journeys.py (E2E flows)

---

## Phase 13: Polish & Documentation

**Purpose**: Final polish and documentation updates

- [ ] T096 [P] Update phase2/backend/README.md with Phase 3 chat API documentation
- [ ] T097 [P] Update phase2/frontend/README.md with chat component documentation
- [ ] T098 [P] Generate OpenAPI docs (verify /api/v1/docs includes chat endpoints)
- [ ] T099 Run quickstart.md validation scenarios
- [ ] T100 Final code review and cleanup

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies - can start immediately
- **Phase 2 (Foundational)**: Depends on Phase 1 - BLOCKS all user stories
- **Phase 3-8 (User Stories)**: All depend on Phase 2 completion
  - US1 & US2 (P1): Can run in parallel after Phase 2
  - US3 & US4 (P2): Can run in parallel after US1/US2
  - US5 & US6 (P3): Can run in parallel after US3/US4
- **Phase 9 (Frontend)**: Can start after Phase 2, parallel with backend user stories
- **Phase 10-12 (Polish)**: Depends on Phase 3-9 completion
- **Phase 13 (Documentation)**: Depends on all implementation complete

### User Story Dependencies

| Story | Priority | Can Start After | Dependencies |
|-------|----------|-----------------|--------------|
| US1: Create Task | P1 | Phase 2 | None |
| US2: List Tasks | P1 | Phase 2 | None (can run parallel with US1) |
| US3: Complete Task | P2 | Phase 2 | None (benefits from US1 test data) |
| US4: Update Task | P2 | Phase 2 | None (benefits from US1 test data) |
| US5: Delete Task | P3 | Phase 2 | None (benefits from US1 test data) |
| US6: Resume Conversation | P3 | Phase 2 | US1 (needs conversations to resume) |

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration

### Parallel Opportunities

**Phase 1 (all [P] tasks):**
```
T002, T003, T004, T005, T006 can run in parallel
```

**Phase 2 (tools):**
```
T019, T020, T021, T022, T023 can run in parallel (after T016-T018)
```

**User Stories:**
```
US1 and US2 can run in parallel
US3 and US4 can run in parallel
US5 and US6 can run in parallel
```

**Frontend (components):**
```
T066, T067 can run in parallel
T069, T070, T071 can run in parallel
```

---

## Implementation Strategy

### MVP First (User Story 1 + 2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Create Task)
4. Complete Phase 4: User Story 2 (List Tasks)
5. **STOP and VALIDATE**: Test US1 + US2 independently
6. Deploy/demo if ready - this is a functional MVP!

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1 + US2 → Test independently → Deploy (MVP with Create + List)
3. Add US3 + US4 → Test independently → Deploy (Add Complete + Update)
4. Add US5 + US6 → Test independently → Deploy (Add Delete + Resume)
5. Add Frontend → Test independently → Deploy (Full UI)
6. Add Polish → Final deployment

### Success Metrics (from spec.md)

| Metric | Target | Verification |
|--------|--------|--------------|
| SC-001 | Create task < 10s | E2E timing test |
| SC-002 | 90% intent accuracy | NLP pattern tests |
| SC-003 | < 3s p95 latency | Performance test |
| SC-005 | 100% message retention | E2E persistence test |
| SC-006 | Zero data leakage | Security tests |
| SC-007 | 100% backward compatibility | Phase 2 tests still pass |

---

## Pre-Implementation Checklist

Before starting T001, verify:

- [ ] Phase 1 authentication system is functional
- [ ] Phase 2 todo CRUD API is functional
- [ ] Development environment set up (Python 3.11+, Node 18+)
- [ ] Database access confirmed (Neon PostgreSQL)
- [ ] OpenAI API key obtained and set in environment
- [ ] All existing Phase 2 tests pass
- [ ] Git repository clean: No uncommitted Phase 2 changes

## Post-Implementation Checklist

After completing T100, verify:

- [ ] All 100 tasks marked as complete
- [ ] Integration tests pass: `pytest tests/integration/`
- [ ] Phase 2 regression tests pass (backward compatibility)
- [ ] Health check returns healthy: `curl /api/v1/health`
- [ ] Frontend builds without errors: `npm run build`
- [ ] Documentation updated
- [ ] Security tests passing (no cross-user data access)
- [ ] Performance targets met (< 3s response)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- ⚠️ CRITICAL: Never accept user_id from AI parameters - always from JWT
- ⚠️ CRITICAL: Confirmation required for delete operations
- 💰 Use mocked OpenAI responses in tests to avoid API costs
