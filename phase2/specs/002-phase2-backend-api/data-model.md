# Data Model Design

**Feature**: Phase II Backend API
**Branch**: `002-phase2-backend-api`
**Date**: 2026-01-08

## Overview

This document defines the conceptual data model for the Phase II Backend API. It describes entities, their attributes, relationships, validation rules, and state transitions without specifying implementation details.

## Core Entities

### 1. Task

**Purpose**: Represents a user's todo item within the multi-tenant task management system.

**Conceptual Attributes**:

| Attribute | Type | Required | Constraints | Description |
|-----------|------|----------|-------------|-------------|
| id | Integer | Yes (system-assigned) | Unique, auto-increment | Unique identifier for the task |
| user_id | String | Yes (from JWT) | Non-null, indexed | References the owning user |
| title | String | Yes | 1-500 characters, non-empty | Task title/summary |
| description | String | No | Max 2000 characters | Detailed task description |
| completed | Boolean | Yes | Default: false | Completion status |
| created_at | Timestamp | Yes (system-assigned) | ISO 8601 UTC | Task creation time |
| updated_at | Timestamp | Yes (system-maintained) | ISO 8601 UTC | Last modification time |

**Validation Rules**:
- `title`: MUST be provided, MUST NOT be empty string, MUST NOT exceed 500 characters
- `description`: OPTIONAL, if provided MUST NOT exceed 2000 characters
- `completed`: MUST be boolean value (true/false), defaults to false on creation
- `user_id`: MUST be extracted from validated JWT token, MUST NOT be null
- `created_at`: System-assigned on creation, immutable
- `updated_at`: System-updated on any modification

**Business Rules**:
- A task MUST belong to exactly one user
- A user can have zero or more tasks
- Task ownership CANNOT be transferred between users
- Task deletion is permanent (hard delete, no soft delete)
- Users can ONLY access (read, update, delete) their own tasks

**State Transitions**:
```
[Not Created] --create--> [Incomplete (completed=false)]
[Incomplete] --update(completed=true)--> [Completed (completed=true)]
[Completed] --update(completed=false)--> [Incomplete]
[Incomplete|Completed] --update(title/description)--> [Same state, updated_at changed]
[Incomplete|Completed] --delete--> [Deleted (removed from database)]
```

**Indexes** (Conceptual):
- Primary index on `id` (unique)
- Index on `user_id` (for user-scoped queries)
- Composite index on `(user_id, completed)` (for filtered list queries)

---

### 2. User (External Entity)

**Purpose**: Represents an authenticated user. User management is external (handled by Better Auth). The backend only references users via `user_id` from JWT tokens.

**Conceptual Attributes** (as understood by backend):

| Attribute | Type | Required | Source | Description |
|-----------|------|----------|--------|-------------|
| user_id | String | Yes | JWT claim (`sub` or `user_id`) | Unique user identifier |

**Backend Responsibilities**:
- Extract `user_id` from validated JWT tokens
- Use `user_id` for task ownership association
- Never store or manage user credentials
- Never create/update/delete users

**External System** (Better Auth):
- Handles user registration
- Handles user login
- Issues JWT tokens with `user_id` claim
- Manages user sessions and token refresh

---

## Entity Relationships

### Task → User (Many-to-One)

**Relationship**: Each Task belongs to exactly one User

**Cardinality**:
- One User can have zero or many Tasks (1:N)
- One Task belongs to exactly one User (N:1)

**Referential Integrity**:
- `task.user_id` references the user identified in JWT
- User deletion handled externally (Better Auth)
- Orphaned task handling: If user deleted externally, tasks become inaccessible but backend does not cascade delete (implementation decision deferred)

**Query Patterns**:
- "Get all tasks for user X": Filter tasks by `user_id = X`
- "Get task Y for user X": Filter by `id = Y AND user_id = X`
- "Count tasks for user X": Count where `user_id = X`

---

## Data Isolation & Multi-Tenancy

### User Isolation Rules

**Principle**: Strict tenant isolation MUST be enforced at all data access points.

**Implementation Requirements**:
1. **Every** query for tasks MUST include `user_id` filter (extracted from JWT)
2. Service layer MUST accept `user_id` as explicit parameter
3. Route handlers MUST inject authenticated `user_id` from JWT dependency
4. Database queries MUST use parameterized queries via ORM (SQLModel)
5. No global task access; all operations are user-scoped

**Example Query Patterns** (Conceptual):
```
CREATE task: Insert task with user_id from JWT
READ tasks: SELECT * FROM tasks WHERE user_id = <from_jwt>
READ task by ID: SELECT * FROM tasks WHERE id = <id> AND user_id = <from_jwt>
UPDATE task: UPDATE tasks SET ... WHERE id = <id> AND user_id = <from_jwt>
DELETE task: DELETE FROM tasks WHERE id = <id> AND user_id = <from_jwt>
```

**Authorization Checks**:
- If `UPDATE` or `DELETE` affects 0 rows → return 404 (task not found OR not owned)
- Return 403 only when task exists but is not owned (requires separate existence check)
- For security, prefer returning 404 for non-owned tasks to avoid information disclosure

---

## Data Constraints

### Database-Level Constraints

**Task Table**:
- Primary Key: `id` (auto-increment, unique)
- Not Null: `user_id`, `title`, `completed`, `created_at`, `updated_at`
- Check Constraints:
  - `length(title) >= 1 AND length(title) <= 500`
  - `length(description) <= 2000` (if not null)
- Default Values:
  - `completed` defaults to `false`
  - `created_at` defaults to current timestamp
  - `updated_at` defaults to current timestamp, updates on modification

**Referential Integrity**:
- `user_id` is a logical foreign key (no database FK constraint since user table is external)
- Tasks are isolated per user; no cross-user relationships

---

## Validation Rules Summary

### Task Creation Validation

**Required Fields**:
- `title` (from request body)
- `user_id` (from JWT, not request body)

**Optional Fields**:
- `description` (from request body)

**Auto-Assigned Fields**:
- `id` (database)
- `completed` (defaults to false)
- `created_at` (database)
- `updated_at` (database)

**Validation Logic**:
1. Verify title is present and non-empty
2. Verify title length ≤ 500 characters
3. If description provided, verify length ≤ 2000 characters
4. Extract user_id from validated JWT
5. Set completed = false
6. Let database assign id, created_at, updated_at

**Failure Responses**:
- Missing title → 400 Bad Request
- Title too long → 400 Bad Request
- Description too long → 400 Bad Request

---

### Task Update Validation

**Updatable Fields**:
- `title` (optional in update request)
- `description` (optional in update request)
- `completed` (optional in update request)

**Immutable Fields**:
- `id` (cannot be changed)
- `user_id` (cannot be changed/transferred)
- `created_at` (cannot be changed)

**Auto-Updated Fields**:
- `updated_at` (set to current timestamp on any change)

**Validation Logic**:
1. Verify at least one field provided
2. If title provided, verify non-empty and ≤ 500 characters
3. If description provided, verify ≤ 2000 characters
4. If completed provided, verify is boolean
5. Verify task exists AND belongs to user (from JWT)
6. Update only specified fields
7. Update `updated_at` timestamp

**Failure Responses**:
- No fields provided → 400 Bad Request
- Invalid title/description → 400 Bad Request
- Invalid completed value → 400 Bad Request
- Task not owned by user → 403 Forbidden (or 404 for security)
- Task does not exist → 404 Not Found

---

## Pagination & Filtering

### Pagination Parameters

**Query Parameters** (for list tasks endpoint):
- `page`: Integer, default 1, minimum 1
- `page_size`: Integer, default 20, minimum 1, maximum 100

**Pagination Logic**:
- Calculate offset: `(page - 1) * page_size`
- Query: `SELECT * FROM tasks WHERE user_id = X LIMIT page_size OFFSET offset`
- Count total: `SELECT COUNT(*) FROM tasks WHERE user_id = X`
- Calculate total pages: `ceil(total_count / page_size)`

**Response Metadata**:
```json
{
  "tasks": [...],
  "pagination": {
    "total_count": 42,
    "page": 2,
    "page_size": 20,
    "total_pages": 3
  }
}
```

---

### Filtering Parameters

**Query Parameters** (for list tasks endpoint):
- `completed`: Boolean (true/false), optional

**Filter Logic**:
- If `completed` not provided: Return all tasks for user
- If `completed=true`: Return only completed tasks for user
- If `completed=false`: Return only incomplete tasks for user

**Combined Query** (pagination + filtering):
```
SELECT * FROM tasks
WHERE user_id = X
  AND (completed = Y OR Y IS NULL)
ORDER BY created_at DESC
LIMIT page_size OFFSET offset
```

---

## Data Model Assumptions

1. **User ID Format**: User IDs from JWT are strings (Better Auth convention)
2. **Task ID Format**: Auto-incrementing integers (database-generated)
3. **Timestamps**: Stored in UTC, returned in ISO 8601 format
4. **Timezone Handling**: All timestamps UTC, client responsible for timezone conversion
5. **Soft Delete**: NOT implemented; deletion is permanent
6. **Audit Trail**: NOT implemented; no history of changes
7. **Concurrent Updates**: Last-write-wins; no optimistic locking initially
8. **Orphaned Tasks**: If user deleted externally, tasks remain in database but become inaccessible (cleanup strategy TBD)

---

## Data Model Compliance

### Constitution Alignment

This data model aligns with the Phase II Backend Constitution:

✅ **Principle IV (Multi-Tenant Isolation)**: Every query includes user_id filter, service layer enforces ownership
✅ **Principle V (Clean Architecture)**: Data model is separate from API contracts and business logic
✅ **Principle VI (SQLModel-Only)**: Model designed for SQLModel ORM implementation
✅ **Principle VII (Error Handling)**: Validation rules map to HTTP status codes
✅ **Principle VIII (Environment Config)**: No hardcoded values in data model

### Specification Alignment

This data model satisfies all functional requirements:

✅ **FR-001 to FR-006**: Authentication enforced via user_id from JWT
✅ **FR-007 to FR-016**: Task creation with validation
✅ **FR-017 to FR-025**: Task retrieval with pagination and filtering
✅ **FR-026 to FR-035**: Task updates with ownership checks
✅ **FR-036 to FR-041**: Task deletion with authorization
✅ **FR-042 to FR-045**: PostgreSQL persistence with constraints
✅ **FR-046 to FR-055**: Model supports REST API requirements

---

## Next Steps

With the data model defined, the next phase will:
1. Generate OpenAPI contracts for all endpoints
2. Define request/response schemas (Pydantic models)
3. Map validation rules to API-level validation
4. Design service layer interfaces
5. Plan database migration structure
