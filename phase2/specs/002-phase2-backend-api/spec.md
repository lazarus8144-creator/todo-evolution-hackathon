# Feature Specification: Phase II Backend API

**Feature Branch**: `002-phase2-backend-api`
**Created**: 2026-01-08
**Status**: Draft
**Input**: User description: "Phase II Backend API - Production-grade multi-user Todo backend with FastAPI, SQLModel, Neon PostgreSQL, and JWT authentication"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Authenticated User Creates New Task (Priority: P1)

As an authenticated user, I need to create a new task with a title and optional description so that I can track my work items.

**Why this priority**: Task creation is the core functionality of a todo application. Without the ability to create tasks, the application has no purpose. This represents the minimum viable product.

**Independent Test**: Can be fully tested by authenticating a user, submitting a task creation request with valid data, and verifying the task appears in the user's task list with a unique identifier and correct attributes.

**Acceptance Scenarios**:

1. **Given** an authenticated user with a valid JWT token, **When** they submit a request to create a task with title "Complete project report", **Then** the system creates the task, assigns it a unique identifier, associates it with the authenticated user, and returns the created task details including ID, title, creation timestamp, and completed status (false by default)

2. **Given** an authenticated user with a valid JWT token, **When** they submit a request to create a task with title "Review documentation" and description "Check for accuracy and completeness", **Then** the system creates the task with both title and description, returns the complete task object, and the task is retrievable in subsequent requests

3. **Given** an authenticated user with a valid JWT token, **When** they attempt to create a task without providing a title, **Then** the system rejects the request with a validation error indicating that title is required

---

### User Story 2 - Authenticated User Retrieves Their Tasks (Priority: P1)

As an authenticated user, I need to view all my tasks so that I can see what work I need to complete.

**Why this priority**: Viewing tasks is equally critical as creating them. Users must be able to see their tasks to derive any value from the application. This is part of the MVP.

**Independent Test**: Can be fully tested by authenticating a user, creating several tasks for that user, requesting the task list, and verifying that all created tasks are returned and belong only to that user.

**Acceptance Scenarios**:

1. **Given** an authenticated user with 5 existing tasks, **When** they request their task list, **Then** the system returns all 5 tasks with complete details (ID, title, description, completed status, creation timestamp, user association)

2. **Given** an authenticated user with no tasks, **When** they request their task list, **Then** the system returns an empty list with a successful response

3. **Given** an authenticated user with 50 tasks, **When** they request their task list with pagination (10 items per page, page 2), **Then** the system returns tasks 11-20 along with pagination metadata (total count, current page, total pages)

4. **Given** two different authenticated users (User A and User B) where User A has 3 tasks and User B has 5 tasks, **When** User A requests their task list, **Then** the system returns only User A's 3 tasks and none of User B's tasks

---

### User Story 3 - Authenticated User Retrieves Single Task (Priority: P2)

As an authenticated user, I need to retrieve details of a specific task by its identifier so that I can view full task information.

**Why this priority**: While viewing a single task is useful, users can accomplish most work with the full task list. This enables detailed task views in a UI but is not essential for MVP.

**Independent Test**: Can be fully tested by authenticating a user, creating a task, noting its ID, requesting that specific task by ID, and verifying the returned task matches the created task.

**Acceptance Scenarios**:

1. **Given** an authenticated user with an existing task (ID: 123), **When** they request task 123, **Then** the system returns the complete task details for task 123

2. **Given** an authenticated user, **When** they request a task ID that does not exist (ID: 999), **Then** the system returns a 404 error with a clear message indicating the task was not found

3. **Given** an authenticated user (User A) and another user's task (User B's task with ID: 456), **When** User A attempts to request task 456, **Then** the system returns a 404 error (treating non-owned tasks as if they don't exist to prevent information disclosure)

---

### User Story 4 - Authenticated User Updates Task (Priority: P2)

As an authenticated user, I need to update my task's title, description, or completion status so that I can keep my task information accurate and mark tasks as complete.

**Why this priority**: Updating tasks is important for task management, especially marking tasks complete. However, users can work effectively with create and read operations initially.

**Independent Test**: Can be fully tested by authenticating a user, creating a task, submitting an update request with changed attributes, and verifying the task reflects the updates.

**Acceptance Scenarios**:

1. **Given** an authenticated user with an existing task (ID: 123, title: "Old Title", completed: false), **When** they update task 123 with new title "New Title" and completed: true, **Then** the system updates the task and returns the updated task with modified timestamp

2. **Given** an authenticated user with an existing task (ID: 123), **When** they update only the description field, **Then** the system updates only the description and preserves all other fields unchanged

3. **Given** an authenticated user (User A) and another user's task (User B's task with ID: 456), **When** User A attempts to update task 456, **Then** the system returns a 403 Forbidden error indicating insufficient permissions

4. **Given** an authenticated user with an existing task (ID: 123), **When** they attempt to update the task with an empty title, **Then** the system rejects the update with a validation error

---

### User Story 5 - Authenticated User Deletes Task (Priority: P2)

As an authenticated user, I need to delete tasks that are no longer needed so that I can keep my task list clean and relevant.

**Why this priority**: Deleting tasks is valuable for task hygiene but not critical for initial functionality. Users can work with the application without deletion capability.

**Independent Test**: Can be fully tested by authenticating a user, creating a task, deleting that task, and verifying it no longer appears in the task list or is retrievable.

**Acceptance Scenarios**:

1. **Given** an authenticated user with an existing task (ID: 123), **When** they delete task 123, **Then** the system removes the task permanently and returns a success confirmation

2. **Given** an authenticated user, **When** they attempt to delete a task that does not exist (ID: 999), **Then** the system returns a 404 error

3. **Given** an authenticated user (User A) and another user's task (User B's task with ID: 456), **When** User A attempts to delete task 456, **Then** the system returns a 403 Forbidden error

4. **Given** an authenticated user with a task (ID: 123), **When** they delete task 123 and then attempt to retrieve it, **Then** the system returns a 404 error confirming deletion

---

### User Story 6 - Authenticated User Filters Tasks by Status (Priority: P3)

As an authenticated user, I need to filter my tasks by completion status so that I can focus on incomplete work or review completed tasks.

**Why this priority**: Filtering enhances usability but is not essential for basic task management. Users can manually scan their task list initially.

**Independent Test**: Can be fully tested by authenticating a user, creating tasks with different completion statuses, requesting filtered lists, and verifying only matching tasks are returned.

**Acceptance Scenarios**:

1. **Given** an authenticated user with 3 completed tasks and 7 incomplete tasks, **When** they request tasks filtered by status=incomplete, **Then** the system returns only the 7 incomplete tasks

2. **Given** an authenticated user with 3 completed tasks and 7 incomplete tasks, **When** they request tasks filtered by status=completed, **Then** the system returns only the 3 completed tasks

3. **Given** an authenticated user with tasks, **When** they request tasks without any filter, **Then** the system returns all tasks regardless of status

---

### User Story 7 - User Authentication Required for All Operations (Priority: P1)

As a system administrator, I need all task operations to require valid JWT authentication so that unauthorized users cannot access or manipulate task data.

**Why this priority**: Security is non-negotiable and must be enforced from the start. Without authentication, user data isolation is impossible. This is foundational to the MVP.

**Independent Test**: Can be fully tested by attempting to access any task endpoint without a JWT token, with an invalid token, or with an expired token, and verifying all requests are rejected with 401 Unauthorized.

**Acceptance Scenarios**:

1. **Given** a user without any JWT token, **When** they attempt to access any task endpoint (create, read, update, delete), **Then** the system returns a 401 Unauthorized error with a message indicating authentication is required

2. **Given** a user with an invalid JWT token (malformed, incorrect signature, or tampered), **When** they attempt to access any task endpoint, **Then** the system returns a 401 Unauthorized error with a message indicating the token is invalid

3. **Given** a user with an expired JWT token, **When** they attempt to access any task endpoint, **Then** the system returns a 401 Unauthorized error with a message indicating the token has expired

4. **Given** a user with a valid, non-expired JWT token containing a valid user_id claim, **When** they attempt to access any task endpoint, **Then** the system successfully validates the token and processes the request

---

### Edge Cases

- What happens when a user attempts to create a task with a title exceeding 500 characters?
- How does the system handle concurrent updates to the same task by the same user from different sessions?
- What happens when a user requests page 100 of their task list but only has 10 tasks total?
- How does the system respond to a request with a valid JWT token but the user_id in the token corresponds to a user that no longer exists in the system?
- What happens when a user provides non-boolean values for the completed field (e.g., "yes", 1, null)?
- How does the system handle requests with missing Content-Type headers or incorrect Content-Type?
- What happens when pagination parameters are negative or zero?
- How does the system handle database connection failures or timeouts during task operations?

## Requirements *(mandatory)*

### Functional Requirements

#### Authentication & Authorization

- **FR-001**: System MUST require a valid JWT token for all task management endpoints (no public/unauthenticated access permitted)
- **FR-002**: System MUST validate JWT token signature using the configured secret key
- **FR-003**: System MUST validate JWT token expiration timestamp and reject expired tokens
- **FR-004**: System MUST extract user_id from JWT token claims to identify the authenticated user
- **FR-005**: System MUST return HTTP 401 Unauthorized for missing, invalid, or expired JWT tokens
- **FR-006**: System MUST ensure JWT tokens conform to Better Auth compatibility requirements (standard claims structure)

#### Task Creation

- **FR-007**: System MUST allow authenticated users to create tasks with a title (required) and description (optional)
- **FR-008**: System MUST assign a unique identifier to each created task
- **FR-009**: System MUST automatically associate created tasks with the authenticated user (extracted from JWT)
- **FR-010**: System MUST set default completed status to false for newly created tasks
- **FR-011**: System MUST record creation timestamp for each task
- **FR-012**: System MUST validate that task title is provided and non-empty
- **FR-013**: System MUST validate that task title does not exceed 500 characters
- **FR-014**: System MUST validate that task description (if provided) does not exceed 2000 characters
- **FR-015**: System MUST return HTTP 201 Created with the complete created task object upon successful creation
- **FR-016**: System MUST return HTTP 400 Bad Request for validation failures with specific error details

#### Task Retrieval

- **FR-017**: System MUST allow authenticated users to retrieve a list of all their tasks
- **FR-018**: System MUST filter retrieved tasks to return only tasks belonging to the authenticated user
- **FR-019**: System MUST support pagination for task list retrieval with configurable page size (default: 20 items)
- **FR-020**: System MUST return pagination metadata including total count, current page, page size, and total pages
- **FR-021**: System MUST allow authenticated users to retrieve a single task by its unique identifier
- **FR-022**: System MUST return HTTP 404 Not Found when a requested task does not exist or does not belong to the authenticated user
- **FR-023**: System MUST support filtering tasks by completion status (completed=true/false)
- **FR-024**: System MUST return HTTP 200 OK with task data for successful retrieval operations
- **FR-025**: System MUST return an empty list (not an error) when an authenticated user has no tasks

#### Task Updates

- **FR-026**: System MUST allow authenticated users to update their own tasks
- **FR-027**: System MUST support partial updates (updating only specified fields: title, description, completed)
- **FR-028**: System MUST validate that updated title (if provided) is non-empty and does not exceed 500 characters
- **FR-029**: System MUST validate that updated description (if provided) does not exceed 2000 characters
- **FR-030**: System MUST validate that completed field (if provided) is a boolean value
- **FR-031**: System MUST verify task ownership before allowing updates (user can only update their own tasks)
- **FR-032**: System MUST return HTTP 403 Forbidden when a user attempts to update another user's task
- **FR-033**: System MUST return HTTP 404 Not Found when attempting to update a non-existent task
- **FR-034**: System MUST record update timestamp when a task is modified
- **FR-035**: System MUST return HTTP 200 OK with the updated task object upon successful update

#### Task Deletion

- **FR-036**: System MUST allow authenticated users to delete their own tasks
- **FR-037**: System MUST verify task ownership before allowing deletion (user can only delete their own tasks)
- **FR-038**: System MUST permanently remove deleted tasks from persistent storage
- **FR-039**: System MUST return HTTP 403 Forbidden when a user attempts to delete another user's task
- **FR-040**: System MUST return HTTP 404 Not Found when attempting to delete a non-existent task
- **FR-041**: System MUST return HTTP 204 No Content upon successful deletion

#### Data Persistence

- **FR-042**: System MUST persist all task data in PostgreSQL database
- **FR-043**: System MUST ensure data persists across application restarts
- **FR-044**: System MUST maintain data consistency and integrity through database constraints
- **FR-045**: System MUST ensure task IDs are unique across all users

#### API Design

- **FR-046**: System MUST expose all endpoints under versioned API path `/api/v1`
- **FR-047**: System MUST accept and return JSON-formatted data for all endpoints
- **FR-048**: System MUST use RESTful conventions (GET for retrieval, POST for creation, PUT/PATCH for updates, DELETE for deletion)
- **FR-049**: System MUST return appropriate HTTP status codes for all operations (200, 201, 204, 400, 401, 403, 404, 422, 500)
- **FR-050**: System MUST provide clear, descriptive error messages in a consistent JSON error response format

#### Error Handling

- **FR-051**: System MUST return HTTP 400 Bad Request for malformed JSON or invalid request format
- **FR-052**: System MUST return HTTP 422 Unprocessable Entity for semantic validation failures
- **FR-053**: System MUST return HTTP 500 Internal Server Error for unexpected server errors
- **FR-054**: System MUST NOT expose sensitive information (stack traces, database details, secrets) in error responses
- **FR-055**: System MUST log all errors with appropriate severity levels for debugging and monitoring

### Key Entities

- **Task**: Represents a user's todo item with the following conceptual attributes:
  - Unique identifier (assigned by system)
  - Title (required, user-provided, maximum 500 characters)
  - Description (optional, user-provided, maximum 2000 characters)
  - Completed status (boolean, defaults to false)
  - User association (references the owning user, derived from JWT)
  - Creation timestamp (assigned by system)
  - Last updated timestamp (maintained by system)

- **User**: Represents an authenticated user identified by user_id claim from JWT token. The authentication and user management is handled externally by Better Auth; the backend only consumes and validates JWT tokens containing user identity.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Authenticated users can create a new task and see it appear in their task list within 2 seconds
- **SC-002**: System successfully prevents cross-user data access - users attempting to access another user's task receive an error (100% isolation)
- **SC-003**: All task operations (create, read, update, delete) return responses within 500 milliseconds under normal load (up to 100 concurrent users)
- **SC-004**: System successfully rejects 100% of requests with missing, invalid, or expired JWT tokens with appropriate error messages
- **SC-005**: Users can successfully complete the entire task lifecycle (create, view, update to completed, delete) without errors
- **SC-006**: Task list pagination correctly handles collections of up to 10,000 tasks per user without performance degradation
- **SC-007**: System maintains 99.9% uptime for task operations over a 24-hour period
- **SC-008**: All validation errors provide clear, actionable error messages that guide users to correct their requests
- **SC-009**: Database maintains data consistency with zero data loss during normal operations
- **SC-010**: System handles concurrent requests from the same user without data corruption or race conditions

## Non-Functional Requirements

### Security

- **NFR-001**: JWT authentication MUST be enforced on every endpoint with no exceptions
- **NFR-002**: User data isolation MUST be guaranteed at the service layer (defense in depth)
- **NFR-003**: JWT secrets MUST be loaded from environment variables, never hardcoded
- **NFR-004**: Database credentials MUST be loaded from environment variables
- **NFR-005**: System MUST NOT expose sensitive information in error responses or logs
- **NFR-006**: Input validation MUST be performed on all user-provided data to prevent injection attacks

### Performance

- **NFR-007**: API response time MUST be under 500ms for individual task operations (p95)
- **NFR-008**: System MUST support at least 100 concurrent authenticated users
- **NFR-009**: Task list retrieval with pagination MUST perform efficiently for users with up to 10,000 tasks
- **NFR-010**: Database connection pooling MUST be configured appropriately for serverless PostgreSQL

### Reliability

- **NFR-011**: System MUST handle database connection failures gracefully with appropriate error responses
- **NFR-012**: System MUST implement proper transaction management to ensure data consistency
- **NFR-013**: Failed operations MUST NOT leave the database in an inconsistent state

### Maintainability

- **NFR-014**: All API endpoints MUST be documented with clear request/response schemas
- **NFR-015**: Error codes MUST be consistent and well-documented
- **NFR-016**: System MUST use structured logging for debugging and monitoring
- **NFR-017**: Configuration MUST be externalized via environment variables (database URL, JWT secret, CORS origins, etc.)

### Scalability

- **NFR-018**: System MUST be designed to work with serverless PostgreSQL (Neon) connection limits
- **NFR-019**: API design MUST support horizontal scaling (stateless operations)
- **NFR-020**: Pagination MUST be implemented to handle growing task collections efficiently

## API Endpoint Specifications

### Endpoint: Create Task

- **Purpose**: Create a new task for the authenticated user
- **HTTP Method**: POST
- **Path**: `/api/v1/tasks`
- **Authentication**: Required (JWT token in Authorization header: `Bearer <token>`)

**Request Schema**:
```json
{
  "title": "string (required, 1-500 characters)",
  "description": "string (optional, max 2000 characters)"
}
```

**Validation Rules**:
- title: Required, non-empty, maximum 500 characters
- description: Optional, maximum 2000 characters if provided

**Success Response** (HTTP 201 Created):
```json
{
  "id": "integer or UUID",
  "title": "string",
  "description": "string or null",
  "completed": false,
  "user_id": "string (from JWT)",
  "created_at": "ISO 8601 timestamp",
  "updated_at": "ISO 8601 timestamp"
}
```

**Error Responses**:
- **401 Unauthorized**: Missing, invalid, or expired JWT token
  ```json
  {
    "error": {
      "code": "UNAUTHORIZED",
      "message": "Valid authentication token required"
    }
  }
  ```
- **400 Bad Request**: Missing required field or validation failure
  ```json
  {
    "error": {
      "code": "VALIDATION_ERROR",
      "message": "Validation failed",
      "details": {
        "title": "Title is required and must not exceed 500 characters"
      }
    }
  }
  ```
- **500 Internal Server Error**: Unexpected server error

---

### Endpoint: List Tasks

- **Purpose**: Retrieve all tasks for the authenticated user with pagination and optional filtering
- **HTTP Method**: GET
- **Path**: `/api/v1/tasks`
- **Authentication**: Required (JWT token in Authorization header: `Bearer <token>`)

**Query Parameters**:
- `page`: integer (optional, default: 1, minimum: 1)
- `page_size`: integer (optional, default: 20, minimum: 1, maximum: 100)
- `completed`: boolean (optional, filter by completion status)

**Validation Rules**:
- page: Must be positive integer
- page_size: Must be between 1 and 100
- completed: Must be boolean (true/false) if provided

**Success Response** (HTTP 200 OK):
```json
{
  "tasks": [
    {
      "id": "integer or UUID",
      "title": "string",
      "description": "string or null",
      "completed": boolean,
      "user_id": "string",
      "created_at": "ISO 8601 timestamp",
      "updated_at": "ISO 8601 timestamp"
    }
  ],
  "pagination": {
    "total_count": integer,
    "page": integer,
    "page_size": integer,
    "total_pages": integer
  }
}
```

**Error Responses**:
- **401 Unauthorized**: Missing, invalid, or expired JWT token
- **400 Bad Request**: Invalid query parameters
- **500 Internal Server Error**: Unexpected server error

---

### Endpoint: Get Single Task

- **Purpose**: Retrieve a specific task by ID for the authenticated user
- **HTTP Method**: GET
- **Path**: `/api/v1/tasks/{task_id}`
- **Authentication**: Required (JWT token in Authorization header: `Bearer <token>`)

**Path Parameters**:
- `task_id`: Task identifier (integer or UUID)

**Success Response** (HTTP 200 OK):
```json
{
  "id": "integer or UUID",
  "title": "string",
  "description": "string or null",
  "completed": boolean,
  "user_id": "string",
  "created_at": "ISO 8601 timestamp",
  "updated_at": "ISO 8601 timestamp"
}
```

**Error Responses**:
- **401 Unauthorized**: Missing, invalid, or expired JWT token
- **404 Not Found**: Task does not exist or does not belong to authenticated user
  ```json
  {
    "error": {
      "code": "TASK_NOT_FOUND",
      "message": "Task not found"
    }
  }
  ```
- **500 Internal Server Error**: Unexpected server error

---

### Endpoint: Update Task

- **Purpose**: Update an existing task for the authenticated user
- **HTTP Method**: PATCH
- **Path**: `/api/v1/tasks/{task_id}`
- **Authentication**: Required (JWT token in Authorization header: `Bearer <token>`)

**Path Parameters**:
- `task_id`: Task identifier (integer or UUID)

**Request Schema** (all fields optional, at least one required):
```json
{
  "title": "string (optional, 1-500 characters)",
  "description": "string (optional, max 2000 characters)",
  "completed": boolean (optional)
}
```

**Validation Rules**:
- At least one field must be provided
- title: If provided, must be non-empty and maximum 500 characters
- description: If provided, maximum 2000 characters
- completed: If provided, must be boolean

**Success Response** (HTTP 200 OK):
```json
{
  "id": "integer or UUID",
  "title": "string",
  "description": "string or null",
  "completed": boolean,
  "user_id": "string",
  "created_at": "ISO 8601 timestamp",
  "updated_at": "ISO 8601 timestamp (updated)"
}
```

**Error Responses**:
- **401 Unauthorized**: Missing, invalid, or expired JWT token
- **403 Forbidden**: Task belongs to another user
  ```json
  {
    "error": {
      "code": "FORBIDDEN",
      "message": "You do not have permission to update this task"
    }
  }
  ```
- **404 Not Found**: Task does not exist
- **400 Bad Request**: No fields provided or validation failure
- **500 Internal Server Error**: Unexpected server error

---

### Endpoint: Delete Task

- **Purpose**: Delete a specific task for the authenticated user
- **HTTP Method**: DELETE
- **Path**: `/api/v1/tasks/{task_id}`
- **Authentication**: Required (JWT token in Authorization header: `Bearer <token>`)

**Path Parameters**:
- `task_id`: Task identifier (integer or UUID)

**Success Response** (HTTP 204 No Content):
No response body

**Error Responses**:
- **401 Unauthorized**: Missing, invalid, or expired JWT token
- **403 Forbidden**: Task belongs to another user
  ```json
  {
    "error": {
      "code": "FORBIDDEN",
      "message": "You do not have permission to delete this task"
    }
  }
  ```
- **404 Not Found**: Task does not exist
- **500 Internal Server Error**: Unexpected server error

---

## Assumptions

The following assumptions have been made where the specification did not provide explicit details:

1. **User Management**: User registration, login, and JWT token issuance are handled by Better Auth (external to this backend). This backend only validates JWT tokens and extracts user identity.

2. **Task ID Format**: Task identifiers will be auto-incrementing integers or UUIDs (implementation detail to be determined during planning).

3. **Timestamp Format**: All timestamps will be stored and returned in ISO 8601 format with UTC timezone.

4. **Pagination Defaults**: Default page size is 20 items, with a maximum of 100 items per page to prevent resource exhaustion.

5. **Character Limits**: Title limited to 500 characters, description limited to 2000 characters based on standard web form practices.

6. **Database Schema**: While the spec focuses on behavior, it assumes a relational schema with tasks table containing necessary fields and proper indexing.

7. **CORS Configuration**: CORS origins will be configurable via environment variables to support frontend integration.

8. **Error Response Format**: All errors follow a consistent JSON structure with error code and message fields.

9. **JWT Claims**: JWT tokens contain at minimum: user_id, exp (expiration), iat (issued at), and optionally iss (issuer) claims.

10. **Soft Delete**: Task deletion is permanent (hard delete) unless requirements change to support task recovery.

11. **Concurrent Updates**: Last-write-wins strategy for concurrent updates (optimistic concurrency control not required initially).

12. **Rate Limiting**: Not specified; assumed to be handled at infrastructure/gateway layer if needed.

## Out of Scope

The following items are explicitly out of scope for Phase II Backend:

1. **Frontend Development**: No HTML, CSS, JavaScript, or UI frameworks
2. **User Registration/Login**: Handled by Better Auth separately
3. **Password Management**: Handled by Better Auth
4. **Email Notifications**: Not required for Phase II
5. **Task Sharing**: Users cannot share tasks with other users
6. **Task Categories/Tags**: Tasks have no categorization beyond completion status
7. **Task Due Dates**: No deadline or reminder functionality
8. **Task Priority Levels**: No priority ranking system
9. **Task Comments/Notes**: No collaborative features
10. **File Attachments**: Tasks are text-only
11. **Search Functionality**: Beyond basic status filtering
12. **Task History/Audit Trail**: No versioning or change history
13. **Deployment Configuration**: Infrastructure and CI/CD not specified
14. **API Rate Limiting**: Assumed to be handled externally if needed
15. **Caching Strategy**: Not required for initial implementation
16. **Real-time Updates**: No WebSocket or push notifications
17. **Data Export**: No ability to export tasks to CSV/JSON
18. **Task Templates**: No reusable task templates
19. **Bulk Operations**: No ability to update/delete multiple tasks at once
20. **Advanced Filtering**: No search by title, date ranges, or complex queries beyond status filter
