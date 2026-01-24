# Feature Specification: Phase 3 AI-Powered Todo Chatbot

**Feature Branch**: `001-phase3-ai-chatbot`
**Created**: 2026-01-20
**Status**: Draft
**Constitution Reference**: `.specify/memory/constitution.md` v1.0.0

## Executive Summary

Phase 3 introduces an AI-native conversational interface to the Todo application, enabling users to manage their tasks through natural language interactions. This capability layer integrates with existing Phase 1 authentication and Phase 2 RESTful CRUD backend without any breaking changes.

Users can create, view, update, complete, and delete tasks using conversational commands through a chat interface. The AI assistant interprets natural language requests, executes appropriate operations via MCP (Model Context Protocol) tools, and responds with human-friendly confirmations. Conversation history persists across sessions, allowing users to resume context-aware interactions.

This feature maintains strict backward compatibility: existing REST API endpoints remain unchanged, the database schema evolves additively only, and traditional UI users are unaffected.

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Create Task via Natural Language (Priority: P1)

As an authenticated user, I want to create tasks by describing them in natural language so that I can quickly capture todos without navigating forms.

**Why this priority**: Task creation is the foundational action. Without it, the conversational interface provides no value. This enables the core "add to my list" use case that users expect from any task manager.

**Independent Test**: Can be fully tested by sending natural language messages like "Add buy groceries to my list" and verifying a task appears in both the chat response and the existing task list UI.

**Acceptance Scenarios**:

1. **Given** an authenticated user in the chat interface, **When** they type "Add 'Buy groceries' to my todo list", **Then** a new task is created with title "Buy groceries" and confirmed with a conversational response.

2. **Given** an authenticated user, **When** they type "Remind me to call mom tomorrow at 5pm", **Then** a task is created with title "Call mom", due date set to tomorrow, and the AI confirms with the resolved date.

3. **Given** an authenticated user, **When** they type "Create a task: finish Phase 3 spec by Friday, high priority", **Then** a task is created with title "finish Phase 3 spec", due date of upcoming Friday, priority "high", and confirmation includes all parsed details.

4. **Given** an authenticated user, **When** they type "Add meeting prep" (no explicit date/priority), **Then** a task is created with title "meeting prep", default medium priority, no due date, and confirmation acknowledges the defaults.

---

### User Story 2 - List/Query Tasks via Natural Language (Priority: P1)

As an authenticated user, I want to view my tasks by asking questions in natural language so that I can quickly understand what I need to do without navigating menus.

**Why this priority**: Viewing tasks is equally essential to creation. Users need to see their tasks to know what to work on. This completes the minimum read/write loop for a functional chatbot.

**Independent Test**: Can be tested by asking "Show me all my tasks" and verifying the response accurately lists tasks matching the user's data.

**Acceptance Scenarios**:

1. **Given** an authenticated user with existing tasks, **When** they type "Show me all my tasks", **Then** the AI responds with a formatted list of all their tasks including titles, status, and due dates.

2. **Given** an authenticated user, **When** they type "What's on my plate for this week?", **Then** the AI responds with tasks due within the current week, formatted conversationally.

3. **Given** an authenticated user, **When** they type "List incomplete tasks sorted by priority", **Then** the AI responds with pending tasks ordered from high to low priority.

4. **Given** an authenticated user, **When** they type "Do I have anything due today?", **Then** the AI responds with today's tasks or confirms none are due.

5. **Given** an authenticated user with no tasks, **When** they type "Show my tasks", **Then** the AI responds gracefully indicating no tasks exist and suggests creating one.

---

### User Story 3 - Mark Task Complete via Natural Language (Priority: P2)

As an authenticated user, I want to mark tasks as done by telling the AI so that I can update my task status without clicking through interfaces.

**Why this priority**: Completing tasks is a core workflow action. Once users can create and view tasks, marking completion is the natural next step for a useful productivity tool.

**Independent Test**: Can be tested by completing a known task via chat and verifying its status changes to completed in both chat confirmation and REST API response.

**Acceptance Scenarios**:

1. **Given** an authenticated user with a task titled "Buy groceries", **When** they type "Mark 'Buy groceries' as done", **Then** the task is marked complete and the AI confirms with an encouraging response.

2. **Given** an authenticated user with a task titled "Phase 3 spec", **When** they type "I finished the Phase 3 spec", **Then** the AI identifies the matching task, marks it complete, and confirms.

3. **Given** an authenticated user with a task ID 42, **When** they type "Complete task #42", **Then** the task is marked complete by ID reference.

4. **Given** an authenticated user with multiple tasks containing "report", **When** they type "Complete the report task", **Then** the AI asks for clarification listing all matching tasks before proceeding.

---

### User Story 4 - Update/Modify Task via Natural Language (Priority: P2)

As an authenticated user, I want to modify task details by describing changes in natural language so that I can adjust deadlines and priorities conversationally.

**Why this priority**: Task updates are common as plans change. This enables users to reschedule and reprioritize without navigating edit forms, supporting dynamic task management.

**Independent Test**: Can be tested by updating a task's due date via chat and verifying the change persists in both chat confirmation and REST API response.

**Acceptance Scenarios**:

1. **Given** an authenticated user with a task "Phase 3 spec" due Friday, **When** they type "Change the deadline for 'Phase 3 spec' to next Monday", **Then** the due date is updated and the AI confirms with before/after dates.

2. **Given** an authenticated user with a task "Call mom" at medium priority, **When** they type "Update task priority of 'Call mom' to urgent", **Then** the priority is changed to high and the AI confirms the update.

3. **Given** an authenticated user with a task "Groceries", **When** they type "Rename 'Groceries' to 'Weekly grocery shopping'", **Then** the title is updated and the AI confirms the change.

4. **Given** an authenticated user referencing a non-existent task, **When** they type "Update 'Unknown task' deadline", **Then** the AI responds that no matching task was found and suggests alternatives.

---

### User Story 5 - Delete Task via Natural Language (Priority: P3)

As an authenticated user, I want to delete tasks by telling the AI so that I can remove obsolete or mistaken entries conversationally.

**Why this priority**: Deletion is less frequent than other operations and destructive, so it's lower priority. However, it completes the CRUD capability set.

**Independent Test**: Can be tested by deleting a specific task and verifying it no longer appears in task lists via both chat and REST API.

**Acceptance Scenarios**:

1. **Given** an authenticated user with a task "Old task", **When** they type "Delete 'Old task'" and confirm, **Then** the task is permanently removed and the AI confirms deletion.

2. **Given** an authenticated user, **When** they type "Delete 'Important project'", **Then** the AI requests explicit confirmation before proceeding with the destructive action.

3. **Given** an authenticated user, **When** they type "Remove all completed tasks from last month", **Then** the AI identifies matching tasks, requests bulk deletion confirmation, and upon confirmation deletes them with a summary.

4. **Given** an authenticated user declining deletion confirmation, **When** they respond "no" to the confirmation prompt, **Then** no tasks are deleted and the AI acknowledges the cancellation.

---

### User Story 6 - Resume Previous Conversation (Priority: P3)

As an authenticated user, I want the AI to remember our previous conversation so that I can continue where I left off without re-explaining context.

**Why this priority**: Conversation persistence enhances user experience but isn't required for core task management functionality. Users can still accomplish tasks without it.

**Independent Test**: Can be tested by creating tasks in one session, closing the interface, returning later, and verifying the AI references or can recall the previous conversation context.

**Acceptance Scenarios**:

1. **Given** an authenticated user who previously discussed project tasks, **When** they return after hours/days, **Then** the AI can reference the previous conversation context naturally.

2. **Given** an authenticated user with conversation history, **When** they open a past conversation, **Then** all previous messages are displayed in order.

3. **Given** an authenticated user, **When** they click "New Conversation", **Then** a fresh context starts without previous conversation pollution.

4. **Given** an authenticated user with a very long conversation (100+ messages), **When** they continue chatting, **Then** the AI maintains relevant context without degraded response quality.

---

### Edge Cases

- **Empty input**: User sends blank message - AI prompts for a task-related request
- **Unrecognized intent**: User sends non-task message like "What's the weather?" - AI politely redirects to task management capabilities
- **Ambiguous task reference**: Multiple tasks match user's description - AI presents disambiguation options
- **Network interruption**: Connection drops mid-conversation - Frontend displays error and allows retry
- **AI service unavailable**: OpenAI API unreachable - System falls back to simplified keyword matching mode
- **Token limit exceeded**: Very long conversation - Context is intelligently truncated preserving recent and relevant messages
- **Concurrent modifications**: User modifies same task via REST API and chat simultaneously - Last write wins, both interfaces reflect final state
- **Special characters in task title**: User creates task with emojis or unicode - System handles properly without corruption
- **Past due dates**: User tries to create task with past due date - AI suggests correction or asks for confirmation
- **Rapid successive requests**: User sends multiple messages quickly - System queues and processes in order

---

## Requirements *(mandatory)*

### Functional Requirements

#### Conversational Interface

- **FR-001**: System MUST provide a chat interface where authenticated users can send natural language messages
- **FR-002**: System MUST interpret user messages to determine task-related intent (create, list, complete, update, delete)
- **FR-003**: System MUST respond to user messages with natural language confirmations and results
- **FR-004**: System MUST handle at least 20 distinct natural language patterns per operation type (see NLP Examples section)
- **FR-005**: System MUST resolve temporal expressions ("tomorrow", "next week", "in 3 days") to specific dates

#### MCP Tool Integration

- **FR-006**: System MUST implement MCP tools for each task operation: create, list, mark_complete, update, delete
- **FR-007**: MCP tools MUST call existing Phase 2 service layer methods for actual data operations
- **FR-008**: MCP tool invocations MUST be logged with tool name, parameters, result, and duration
- **FR-009**: System MUST execute MCP tools within a single request-response cycle (no long-running tool calls)
- **FR-010**: MCP tools MUST NOT accept user_id as a parameter - user identity comes from JWT only

#### Conversation Persistence

- **FR-011**: System MUST store conversation messages (user and assistant) in persistent storage
- **FR-012**: System MUST associate conversations with the authenticated user for isolation
- **FR-013**: System MUST load conversation history when user resumes a previous conversation
- **FR-014**: System MUST support creating new conversations without prior context
- **FR-015**: System MUST automatically generate conversation titles from the first user message

#### Authentication & Security

- **FR-016**: All chat endpoints MUST require valid JWT authentication (reuse Phase 1 auth)
- **FR-017**: Users MUST only see and interact with their own tasks and conversations
- **FR-018**: System MUST NOT leak task data between users through AI responses
- **FR-019**: JWT user_id MUST be the sole source of user identity for all operations
- **FR-020**: System MUST NOT store secrets, API keys, or tokens in conversation messages

#### Backward Compatibility

- **FR-021**: Phase 2 REST API endpoints (`/api/v1/tasks/*`) MUST remain functional and unchanged
- **FR-022**: Phase 1 authentication endpoints MUST remain functional and unchanged
- **FR-023**: Existing database schema for tasks MUST NOT have breaking modifications
- **FR-024**: Tasks created via chat MUST be visible in traditional REST API responses
- **FR-025**: Tasks created via REST API MUST be accessible via chat interface

#### Error Handling & Graceful Degradation

- **FR-026**: System MUST provide user-friendly error messages for all failure scenarios
- **FR-027**: System MUST fall back to simplified keyword matching when AI service is unavailable
- **FR-028**: System MUST request confirmation before destructive operations (delete)
- **FR-029**: System MUST present disambiguation options when multiple tasks match a reference
- **FR-030**: System MUST handle rate limiting gracefully with appropriate user messaging

### Key Entities

- **Conversation**: Represents a chat session; contains an auto-generated title, creation timestamp, archive status; belongs to exactly one user
- **Message**: A single exchange in a conversation; has a role (user/assistant/system), content text, optional tool call metadata, creation timestamp; belongs to exactly one conversation
- **Task** (existing from Phase 2): User's todo item; has title, description, due date, priority, completion status; belongs to exactly one user

---

## Natural Language Processing Examples

The system MUST recognize and correctly handle the following input patterns:

| # | User Input | Intent | Tool | Parameters Extracted |
|---|------------|--------|------|---------------------|
| 1 | "Add meeting prep to my list" | CREATE | todo.create | title: "meeting prep" |
| 2 | "Create a task called quarterly review" | CREATE | todo.create | title: "quarterly review" |
| 3 | "Remind me to call mom tomorrow" | CREATE | todo.create | title: "call mom", due_date: tomorrow |
| 4 | "Add buy groceries, high priority" | CREATE | todo.create | title: "buy groceries", priority: high |
| 5 | "I need to finish the report by Friday" | CREATE | todo.create | title: "finish the report", due_date: Friday |
| 6 | "Show me all my tasks" | LIST | todo.list | (no filters) |
| 7 | "What do I need to do today?" | LIST | todo.list | due_date: today |
| 8 | "List incomplete tasks" | LIST | todo.list | status: pending |
| 9 | "What's due this week?" | LIST | todo.list | due_date_start: week_start, due_date_end: week_end |
| 10 | "Show high priority items" | LIST | todo.list | priority: high |
| 11 | "I'm done with the report" | COMPLETE | todo.mark_complete | title_match: "report" |
| 12 | "Mark grocery shopping as complete" | COMPLETE | todo.mark_complete | title_match: "grocery shopping" |
| 13 | "Finished task #15" | COMPLETE | todo.mark_complete | todo_id: 15 |
| 14 | "Check off the meeting prep" | COMPLETE | todo.mark_complete | title_match: "meeting prep" |
| 15 | "Change deadline for report to Monday" | UPDATE | todo.update | title_match: "report", due_date: Monday |
| 16 | "Make groceries high priority" | UPDATE | todo.update | title_match: "groceries", priority: high |
| 17 | "Rename 'call' to 'call mom about birthday'" | UPDATE | todo.update | title_match: "call", title: "call mom about birthday" |
| 18 | "Push back project review by 2 days" | UPDATE | todo.update | title_match: "project review", due_date: +2days |
| 19 | "Delete the old draft" | DELETE | todo.delete | title_match: "old draft" |
| 20 | "Remove task #7" | DELETE | todo.delete | todo_id: 7 |
| 21 | "Clear all completed tasks" | DELETE | todo.delete | delete_all_completed: true |
| 22 | "Cancel the meeting prep task" | DELETE | todo.delete | title_match: "meeting prep" |
| 23 | "What's on my plate?" | LIST | todo.list | (no filters, colloquial) |
| 24 | "Got anything urgent?" | LIST | todo.list | priority: high |
| 25 | "Help me add a task" | CREATE (guided) | N/A | (initiate guided flow) |

---

## MCP Tool Specifications

### Tool 1: todo.create

**Description**: Creates a new todo task for the authenticated user

**Parameters**:
- `title` (required, string): Task title extracted from user message
- `description` (optional, string): Additional task details
- `due_date` (optional, date): Resolved deadline from temporal expressions
- `priority` (optional, enum: low/medium/high): Default medium if unspecified

**Success Response**: Created task object with ID, title, and all set fields
**Error Response**: Validation errors (empty title, past due date if disallowed)

### Tool 2: todo.list

**Description**: Retrieves todos for the authenticated user with optional filters

**Parameters**:
- `status` (optional, enum: pending/completed): Filter by completion state
- `due_date_start` (optional, date): Start of date range filter
- `due_date_end` (optional, date): End of date range filter
- `priority` (optional, enum: low/medium/high): Filter by priority level

**Success Response**: Array of matching task objects
**Error Response**: None expected (empty array for no matches)

### Tool 3: todo.mark_complete

**Description**: Marks one or more todos as completed

**Parameters**:
- `todo_id` (optional, uuid): Specific task ID to complete
- `title_match` (optional, string): Substring to match against task titles

**Constraint**: Either todo_id OR title_match must be provided
**Success Response**: Updated task object(s) showing completed status
**Error Response**: No matching task found, ambiguous match requiring clarification

### Tool 4: todo.update

**Description**: Updates fields of an existing todo

**Parameters**:
- `todo_id` (required if no title_match, uuid): Task to update
- `title_match` (alternative, string): Find task by title substring
- `title` (optional, string): New task title
- `description` (optional, string): New description
- `due_date` (optional, date): New deadline
- `priority` (optional, enum): New priority level

**Success Response**: Updated task object with all current field values
**Error Response**: No matching task found, ambiguous match

### Tool 5: todo.delete

**Description**: Permanently deletes one or more todos

**Parameters**:
- `todo_id` (optional, uuid): Specific task to delete
- `title_match` (optional, string): Delete task matching title
- `delete_all_completed` (optional, boolean): Bulk delete all completed tasks

**Constraint**: Requires confirmation before execution
**Success Response**: Count of deleted tasks, list of deleted task titles
**Error Response**: No matching task found, operation cancelled

---

## Conversation Persistence Architecture

### Database Entities

**Conversation**:
- Unique identifier (auto-generated)
- User reference (for isolation)
- Title (auto-generated from first message, max 255 characters)
- Created timestamp
- Updated timestamp (last message time)
- Archive flag (soft delete)

**Message**:
- Unique identifier (auto-generated)
- Conversation reference
- Role (user, assistant, or system)
- Content (message text)
- Tool calls metadata (for audit trail)
- Created timestamp

### Context Window Strategy

1. Load the most recent 50 messages from the active conversation
2. If total token count exceeds 8,000 tokens, truncate oldest messages while preserving:
   - System prompt with user context
   - Most recent 10 user/assistant exchanges
3. For very long conversations (100+ messages), summarize truncated history in system context

### Stateless Server Compliance

- No conversation state stored in memory on backend
- Every request includes JWT and conversation ID
- Backend reconstructs full context from database on each request
- Frontend manages conversation selection and display

---

## Error Handling & AI Suggestion Strategies

### Error Categories

| Category | Trigger | User-Facing Response | System Action |
|----------|---------|---------------------|---------------|
| Authentication | Invalid/missing JWT | "I need you to log in again to access your tasks." | Return 401, redirect to login |
| Authorization | Cross-user access attempt | "I can only show you your own tasks." | Log security event, return empty |
| Validation | Invalid date, empty title | "I can't create tasks with past due dates. Did you mean tomorrow?" | Request clarification |
| Ambiguity | Multiple task matches | "I found 3 tasks with 'report': 1) Q4 Report, 2) Expense Report. Which one?" | Present options |
| Database | Connection failure | "I'm having trouble accessing your tasks. Please try again in a moment." | Return 503, log error |
| AI Service | Rate limit/timeout | "I'm experiencing high demand. Please wait a moment and try again." | Exponential backoff |

### Graceful Degradation

When AI inference service is unavailable:
1. Fall back to keyword-based intent matching:
   - "add", "create", "new" → todo.create
   - "show", "list", "view" → todo.list
   - "done", "complete", "finish" → todo.mark_complete
   - "change", "update", "modify" → todo.update
   - "delete", "remove", "cancel" → todo.delete
2. Respond with: "I'm in simplified mode. Try: 'add [task]' or 'list tasks'"
3. Extract task title from remaining text after keyword

---

## Stateless Server Constraints

### Prohibited Practices

- NEVER store conversation state in application memory or global variables
- NEVER use server-side session storage for user context
- NEVER cache user data between requests
- NEVER assume request ordering or sequence

### Required Practices

- ALWAYS reconstruct conversation context from database per request
- ALWAYS validate JWT on every endpoint
- ALWAYS use user_id from JWT for all data filtering
- ALWAYS treat each API request as independent and complete

---

## User Data Isolation

### Multi-Tenancy Rules

1. Every database query MUST filter by authenticated user_id
2. Conversations can only be accessed by their owner
3. Tasks are only visible/modifiable by their creator
4. MCP tools receive user context from JWT, never from AI parameters
5. AI responses are generated per-user and never cached across users

### Security Test Cases

1. User A creates a task; User B cannot see or modify it
2. User A creates a conversation; User B cannot access message history
3. JWT with tampered user_id is rejected by signature validation
4. Conversation ID guessing does not leak other users' data

---

## ChatKit UI Integration

### Interface Requirements

1. **Message Input**: Text field for typing natural language requests
2. **Message Display**: Chronological list of user and AI messages with clear visual distinction
3. **Conversation Sidebar**: List of user's past conversations with titles and timestamps
4. **New Conversation**: Button to start fresh conversation without prior context
5. **Tool Indicators**: Visual feedback when AI is executing tool operations ("Checking your tasks...")
6. **Error Display**: User-friendly error messages with retry options

### Accessibility

- Keyboard navigation support
- Screen reader compatible message list
- Clear visual contrast for message roles
- Loading states for async operations

---

## Phase 1/Phase 2 Non-Modification Contract

### Guaranteed Unchanged Endpoints

**Phase 1 Authentication**:
- POST /api/auth/signup - Unchanged
- POST /api/auth/login - Unchanged
- POST /api/auth/logout - Unchanged
- GET /api/auth/session - Unchanged
- JWT structure and signing algorithm - Unchanged

**Phase 2 Todo CRUD**:
- GET /api/v1/tasks - Unchanged
- POST /api/v1/tasks - Unchanged
- PATCH /api/v1/tasks/{id} - Unchanged
- DELETE /api/v1/tasks/{id} - Unchanged
- Task database schema - Unchanged (additive columns only for Phase 3)

### Phase 3 New Endpoints

- POST /api/v1/chat/conversations - Create new conversation
- GET /api/v1/chat/conversations - List user's conversations
- GET /api/v1/chat/conversations/{id} - Get conversation with messages
- POST /api/v1/chat/conversations/{id}/messages - Send message and get AI response
- DELETE /api/v1/chat/conversations/{id} - Archive conversation

### Shared Database

- Tasks created via chat appear in REST API responses
- Tasks created via REST API are accessible via chat
- Both interfaces reflect the same source of truth

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can create a task via natural language in under 10 seconds from typing to confirmation
- **SC-002**: AI correctly interprets user intent at least 90% of the time for the 25 documented NLP patterns
- **SC-003**: System responds to chat messages within 3 seconds (p95) under normal load
- **SC-004**: Users can complete a full create-list-complete workflow entirely through conversation
- **SC-005**: Conversation history persists across browser sessions with 100% message retention
- **SC-006**: Zero data leakage between users (verified by security testing)
- **SC-007**: Phase 2 REST API continues functioning with 100% backward compatibility (all existing tests pass)
- **SC-008**: System handles AI service unavailability gracefully with fallback mode functional
- **SC-009**: Chat interface supports 100 concurrent users without degraded response times
- **SC-010**: Users rate the conversational experience as "easy to use" in usability testing (>80% positive)

---

## Assumptions

1. **AI Model**: OpenAI GPT-4 or equivalent via Agents SDK is available for inference
2. **Token Limits**: Context window of at least 8,000 tokens is available
3. **Network Reliability**: Users have stable internet connections for real-time chat
4. **Browser Support**: Modern browsers with JavaScript enabled (Chrome, Firefox, Safari, Edge latest 2 versions)
5. **Authentication Flow**: Users are already authenticated via Phase 1 before accessing chat
6. **Task Schema**: Phase 2 task schema includes: id, user_id, title, description, due_date, priority, is_completed, created_at, updated_at
7. **Timezone Handling**: Temporal expressions are resolved in user's local timezone (detected from browser)
8. **Language**: English language support only for initial release

---

## Appendices

### A. Glossary

| Term | Definition |
|------|------------|
| MCP | Model Context Protocol - Standard for AI tool invocation |
| JWT | JSON Web Token - Authentication credential from Phase 1 |
| ChatKit | Reference to chat UI component library |
| Intent | User's goal as interpreted from natural language |
| Tool Call | AI's decision to invoke an MCP tool to fulfill a request |
| Context Window | Recent conversation history provided to AI for context |
| Graceful Degradation | Fallback behavior when primary service unavailable |

### B. API Endpoint Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v1/chat/conversations | Create new conversation |
| GET | /api/v1/chat/conversations | List user's conversations |
| GET | /api/v1/chat/conversations/{id} | Get conversation details and messages |
| POST | /api/v1/chat/conversations/{id}/messages | Send message, receive AI response |
| DELETE | /api/v1/chat/conversations/{id} | Archive (soft-delete) conversation |

### C. Related Documents

- Constitution: `.specify/memory/constitution.md`
- Phase 2 Backend README: `phase2/backend/README.md`
- Phase 1 README: `phase1/README.md`
