# Implementation Plan: Phase II Backend API

**Branch**: `002-phase2-backend-api` | **Date**: 2026-01-08 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-phase2-backend-api/spec.md`

## Summary

Build a production-grade multi-user todo backend API with FastAPI, SQLModel, Neon PostgreSQL, and JWT authentication. The backend provides RESTful endpoints for task management (CRUD operations) with strict multi-tenant isolation, ensuring users can only access their own tasks. All endpoints require JWT authentication (Better Auth compatible), and the system follows clean architecture principles with separation between API routes, business services, and data models. The implementation supports pagination, filtering by completion status, and maintains data persistence across sessions with comprehensive error handling and environment-based configuration.

**Technical Approach** (from research):
- FastAPI framework with async/await and dependency injection
- SQLModel ORM for type-safe database access and Pydantic integration
- Neon Serverless PostgreSQL with appropriate connection pooling
- JWT validation via python-jose library (Better Auth compatible)
- Alembic for database migrations
- pytest for unit, integration, and contract testing
- Pydantic BaseSettings for environment configuration
- Centralized exception handling with custom domain exceptions
- URL path versioning (`/api/v1`)

---

## Technical Context

**Language/Version**: Python 3.13+
**Primary Dependencies**: FastAPI, SQLModel, python-jose, Alembic, pytest
**Storage**: Neon Serverless PostgreSQL
**Testing**: pytest with pytest-asyncio
**Target Platform**: Linux server (containerizable)
**Project Type**: Backend API (web application - backend only)
**Performance Goals**: <500ms p95 response time, support 100 concurrent users
**Constraints**: <2s task creation/retrieval, serverless PostgreSQL connection limits
**Scale/Scope**: Support 10,000 tasks per user, 100+ concurrent users, horizontal scalability

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Phase II Backend Constitution v1.0.0 Compliance

✅ **Principle I - Spec-Driven Development**:
- All design derived from spec.md
- No implementation code in plan
- All endpoints, schemas, and behaviors specified before implementation

✅ **Principle II - RESTful API Design**:
- API versioning: `/api/v1` prefix on all endpoints
- Resource-oriented design: `/tasks` (plural nouns)
- Semantic HTTP methods: GET (retrieve), POST (create), PATCH (update), DELETE (delete)
- Explicit request/response schemas in OpenAPI contract
- Proper HTTP status codes defined (200, 201, 204, 400, 401, 403, 404, 422, 500)

✅ **Principle III - JWT Authentication & Authorization**:
- JWT required on all endpoints (no exceptions)
- JWT validation via FastAPI dependency (global enforcement)
- Better Auth compatible claims structure
- Token validation: signature, expiration, issuer, user_id claim
- 401 responses for missing/invalid/expired tokens
- Authorization at service layer

✅ **Principle IV - Multi-Tenant Isolation & User Data Security**:
- Every query filters by user_id (from JWT claims)
- User ID extracted from validated JWT, not request body
- Service methods accept user_id as explicit parameter
- Route handlers do not perform authorization (delegated to services)
- 403 Forbidden for unauthorized access to owned resources
- Service layer validates ownership before all modifications

✅ **Principle V - Clean Architecture Separation**:
- Routes (API layer): Request/response orchestration only
- Services (business layer): All business logic and authorization
- Models (data layer): SQLModel schemas, no business logic
- Database sessions via dependency injection
- No business logic in route handlers

✅ **Principle VI - SQLModel-Only Data Access**:
- All database operations via SQLModel ORM
- No raw SQL (unless abstracted via SQLModel)
- Database URL from environment variables
- Connection pooling configured for serverless
- Models inherit from SQLModel base class
- Alembic for schema migrations

✅ **Principle VII - Structured Error Handling**:
- Consistent error response format with code, message, details
- HTTP status codes semantically correct
- Service layer exceptions mapped to HTTP responses
- No stack traces exposed in production
- Validation errors with field-level details

✅ **Principle VIII - Environment-Based Configuration**:
- JWT_SECRET from environment
- DATABASE_URL from environment
- API_CORS_ORIGINS from environment
- Pydantic BaseSettings for configuration loading
- Fail fast on missing required variables
- `.env.example` documents all variables

**Constitution Gate Result**: ✅ **PASS** - All principles satisfied

---

## Project Structure

### Documentation (this feature)

```text
specs/002-phase2-backend-api/
├── spec.md                      # Feature specification
├── plan.md                      # This file (implementation plan)
├── research.md                  # Technology decisions and rationale
├── data-model.md                # Entity definitions and relationships
├── quickstart.md                # Architecture overview and dev guide
├── contracts/
│   └── openapi.yaml             # OpenAPI 3.0 API specification
├── checklists/
│   └── requirements.md          # Spec quality validation
└── tasks.md                     # Generated by /sp.tasks (NOT created yet)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── main.py                  # FastAPI application entry point
│   ├── config.py                # Pydantic Settings (environment config)
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py          # SQLModel table definitions (Task model)
│   │   └── schemas.py           # Pydantic request/response schemas
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── task_service.py      # Task business logic (CRUD + authorization)
│   │   └── exceptions.py        # Domain exceptions (NotFound, Forbidden, etc.)
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── dependencies.py      # JWT validation, DB session dependencies
│   │   ├── errors.py            # FastAPI exception handlers
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── router.py        # APIRouter aggregator for v1
│   │       └── tasks.py         # Task endpoint handlers
│   │
│   └── database/
│       ├── __init__.py
│       ├── connection.py        # SQLAlchemy engine, session factory
│       └── migrations/          # Alembic migration scripts
│           ├── env.py
│           ├── script.py.mako
│           └── versions/
│
├── tests/
│   ├── conftest.py              # pytest fixtures (DB setup, auth mocks)
│   ├── unit/
│   │   ├── test_task_service.py
│   │   └── test_validators.py
│   ├── integration/
│   │   ├── test_task_endpoints.py
│   │   ├── test_auth.py
│   │   └── test_pagination.py
│   └── contract/
│       └── test_openapi_compliance.py
│
├── .env.example                 # Environment variable documentation
├── .gitignore
├── alembic.ini                  # Alembic configuration
├── pyproject.toml               # Python dependencies and project metadata
├── pytest.ini                   # pytest configuration
└── README.md                    # Project README
```

**Structure Decision**: Backend-only structure selected. Frontend is explicitly out of scope for Phase II. Backend follows clean architecture with clear separation: API layer (`api/`), business logic (`services/`), data models (`models/`), and database management (`database/`). Tests organized by type (unit/integration/contract) for clear test boundaries.

---

## Complexity Tracking

No constitutional violations. All complexity is justified and minimal:

- **Clean Architecture**: Required by Principle V for maintainability and testability
- **Dependency Injection**: Required for JWT validation and database sessions per FastAPI best practices
- **Service Layer**: Required by Principles IV and V for authorization enforcement and business logic separation
- **SQLModel**: Mandated by Principle VI, combines SQLAlchemy and Pydantic for type safety
- **Custom Exceptions**: Required by Principle VII for domain exception to HTTP mapping

All patterns are industry-standard for FastAPI applications and align with constitutional requirements.

---

## High-Level Architecture

### System Components

```
┌──────────────────────────────────────────────────────┐
│                    Client (External)                  │
│              (Receives JWT from Better Auth)          │
└────────────────────┬─────────────────────────────────┘
                     │
                     ↓ HTTP Request with JWT
┌──────────────────────────────────────────────────────┐
│                  FastAPI Application                  │
│                                                        │
│  ┌──────────────────────────────────────────────┐   │
│  │         Middleware & Dependencies             │   │
│  │  - CORS validation                            │   │
│  │  - JWT validation (extract user_id)          │   │
│  │  - Database session injection                │   │
│  └──────────────────────────────────────────────┘   │
│                     │                                 │
│                     ↓                                 │
│  ┌──────────────────────────────────────────────┐   │
│  │            API Layer (Routes)                 │   │
│  │  /api/v1/tasks                                │   │
│  │  - Request validation (Pydantic)              │   │
│  │  - Call service layer                         │   │
│  │  - Format responses                           │   │
│  └──────────────────────────────────────────────┘   │
│                     │                                 │
│                     ↓                                 │
│  ┌──────────────────────────────────────────────┐   │
│  │         Service Layer (Business Logic)        │   │
│  │  TaskService                                  │   │
│  │  - Enforce user_id filtering                  │   │
│  │  - Execute business rules                     │   │
│  │  - Validate ownership                         │   │
│  │  - Raise domain exceptions                    │   │
│  └──────────────────────────────────────────────┘   │
│                     │                                 │
│                     ↓                                 │
│  ┌──────────────────────────────────────────────┐   │
│  │           Data Layer (SQLModel ORM)           │   │
│  │  Task model                                   │   │
│  │  - Database queries                           │   │
│  │  - Constraint enforcement                     │   │
│  │  - Transaction management                     │   │
│  └──────────────────────────────────────────────┘   │
└────────────────────┬─────────────────────────────────┘
                     │
                     ↓ SQL Queries
┌──────────────────────────────────────────────────────┐
│           Neon Serverless PostgreSQL                  │
│  - Task storage with user_id isolation                │
│  - Auto-increment IDs                                 │
│  - Timestamp management                               │
│  - Connection pooling                                 │
└──────────────────────────────────────────────────────┘
```

---

## Layer Responsibilities

### 1. API Layer (Routes)

**Purpose**: HTTP request/response handling

**Responsibilities**:
- Receive HTTP requests
- Validate request format (JSON, headers)
- Inject dependencies (user_id from JWT, database session)
- Validate request body against Pydantic schemas
- Call service layer methods
- Format service results as HTTP responses
- Map service exceptions to HTTP status codes

**Does NOT**:
- Execute business logic
- Directly query database
- Perform authorization checks (delegated to service layer)
- Manage transactions

**Key Files**:
- `api/v1/tasks.py`: Task endpoint handlers
- `api/dependencies.py`: JWT validation, DB session injection
- `api/errors.py`: Exception to HTTP response mapping

---

### 2. Service Layer (Business Logic)

**Purpose**: Execute business rules and enforce authorization

**Responsibilities**:
- Implement task CRUD operations
- Enforce user_id filtering on all queries
- Validate ownership before modifications
- Execute domain validation rules (title length, etc.)
- Coordinate database transactions
- Raise domain exceptions for failures

**Does NOT**:
- Handle HTTP concerns (status codes, headers, JSON serialization)
- Directly access request/response objects
- Manage database session lifecycle (injected)

**Key Files**:
- `services/task_service.py`: TaskService class with methods:
  - `create_task(user_id, title, description)`
  - `get_tasks(user_id, page, page_size, completed_filter)`
  - `get_task_by_id(user_id, task_id)`
  - `update_task(user_id, task_id, updates)`
  - `delete_task(user_id, task_id)`
- `services/exceptions.py`: Domain exceptions

---

### 3. Data Layer (Models)

**Purpose**: Define database schema and API contracts

**Responsibilities**:
- Define Task SQLModel (table=True) for database
- Define Pydantic schemas for API requests/responses
- Declare field validation rules (max length, types)
- Define relationships and constraints

**Does NOT**:
- Execute business logic
- Perform authorization
- Handle HTTP concerns

**Key Files**:
- `models/database.py`: Task SQLModel table definition
- `models/schemas.py`: TaskCreateRequest, TaskUpdateRequest, TaskResponse Pydantic models

---

### 4. Database Layer

**Purpose**: Persist data and enforce database constraints

**Responsibilities**:
- Store task data with user_id isolation
- Generate auto-increment IDs
- Manage timestamps (created_at, updated_at)
- Enforce NOT NULL, unique, and check constraints
- Provide connection pooling

**Does NOT**:
- Execute application logic
- Handle authentication/authorization beyond user_id storage

**Key Files**:
- `database/connection.py`: SQLAlchemy engine, session factory with serverless pooling config
- `database/migrations/`: Alembic migration scripts

---

## Authentication & Authorization Flow

### JWT Validation Flow

```
1. Client Request
   ├── Authorization: Bearer <JWT_TOKEN>
   └── Content-Type: application/json

2. FastAPI Dependency: validate_jwt(token)
   ├── Decode JWT with JWT_SECRET
   ├── Verify signature (HMAC-SHA256)
   ├── Verify expiration (exp claim)
   ├── Verify issuer (iss claim, if present)
   ├── Extract user_id from claims (sub or user_id)
   └── Return user_id OR raise 401 Unauthorized

3. Route Handler receives user_id
   ├── user_id: str = Depends(validate_jwt)
   └── Pass user_id to service layer

4. Service Layer enforces authorization
   ├── TaskService.create_task(user_id, ...)
   ├── All queries include: WHERE user_id = <user_id>
   └── Ownership validated before updates/deletes

5. Response
   └── Task data with user_id field populated
```

### JWT Claims Structure (Better Auth Compatible)

```json
{
  "sub": "user_abc123",
  "user_id": "user_abc123",
  "exp": 1704708000,
  "iat": 1704704400,
  "iss": "better-auth"
}
```

**Claims Used**:
- `sub` or `user_id`: User identifier (backend extracts this)
- `exp`: Expiration timestamp (UTC)
- `iat`: Issued at timestamp (UTC)
- `iss`: Issuer (optional, for validation)

---

## Request Lifecycle

### Example: Create Task

**1. Client Request**:
```http
POST /api/v1/tasks
Authorization: Bearer eyJhbGc...
Content-Type: application/json

{
  "title": "Complete project report",
  "description": "Finish Q4 report"
}
```

**2. FastAPI Processing**:
```
Middleware:
  ├── CORS validation (allowed origins from env)
  └── Request logging

Dependencies:
  ├── validate_jwt() → extracts user_id = "user_abc123"
  └── get_db() → creates database session

Route Handler (api/v1/tasks.py):
  ├── Validate request body: TaskCreateRequest
  ├── Call: TaskService.create_task(
  │      user_id="user_abc123",
  │      title="Complete project report",
  │      description="Finish Q4 report"
  │   )
  └── Format response
```

**3. Service Layer (services/task_service.py)**:
```
TaskService.create_task():
  ├── Validate title: 1-500 chars, non-empty ✓
  ├── Validate description: max 2000 chars ✓
  ├── Create Task object:
  │   ├── user_id = "user_abc123" (from JWT)
  │   ├── title = "Complete project report"
  │   ├── description = "Finish Q4 report"
  │   ├── completed = false (default)
  │   └── (id, created_at, updated_at auto-assigned by DB)
  ├── db.add(task)
  ├── db.commit()
  └── return task
```

**4. Database (Neon PostgreSQL)**:
```
INSERT INTO tasks (user_id, title, description, completed, created_at, updated_at)
VALUES ('user_abc123', 'Complete project report', 'Finish Q4 report', false, NOW(), NOW())
RETURNING *;

Result:
  id=123, user_id='user_abc123', title='...', completed=false,
  created_at='2026-01-08T10:30:00Z', updated_at='2026-01-08T10:30:00Z'
```

**5. Response**:
```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "id": 123,
  "user_id": "user_abc123",
  "title": "Complete project report",
  "description": "Finish Q4 report",
  "completed": false,
  "created_at": "2026-01-08T10:30:00Z",
  "updated_at": "2026-01-08T10:30:00Z"
}
```

---

## Dependency Injection Strategy

### Dependencies Overview

| Dependency | Purpose | Scope | Lifecycle |
|------------|---------|-------|-----------|
| `get_current_user` | Validate JWT, extract user_id | Per request | Function execution |
| `get_db` | Provide database session | Per request | Request duration |
| `get_task_service` | Provide TaskService instance | Per request | Request duration |

---

### JWT Validation Dependency

**Purpose**: Extract authenticated user_id from JWT token

**Implementation Pattern** (conceptual):
```python
# api/dependencies.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from jose import JWTError, jwt

oauth2_scheme = HTTPBearer()

async def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
    try:
        payload = jwt.decode(
            token.credentials,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM]
        )
        user_id: str = payload.get("sub") or payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

**Usage**:
```python
@router.post("/tasks")
async def create_task(
    task_data: TaskCreateRequest,
    user_id: str = Depends(get_current_user)
):
    # user_id automatically injected and validated
```

---

### Database Session Dependency

**Purpose**: Provide database session for request duration

**Implementation Pattern** (conceptual):
```python
# database/connection.py
from sqlmodel import create_engine, Session

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=5,
    pool_recycle=300
)

def get_db():
    db = Session(engine)
    try:
        yield db
    finally:
        db.close()
```

**Usage**:
```python
@router.get("/tasks")
async def list_tasks(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # db session automatically managed (commit/rollback)
```

---

## Environment & Configuration Management

### Required Environment Variables

```env
# Database Configuration
DATABASE_URL=postgresql://user:password@host.neon.tech:5432/dbname
# Example: postgresql://user:pass@ep-cool-darkness-12345.us-east-2.aws.neon.tech:5432/todos

# JWT Configuration
JWT_SECRET=<256-bit-cryptographically-random-key>
# Generate with: python -c "import secrets; print(secrets.token_hex(32))"
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=30

# CORS Configuration
API_CORS_ORIGINS=http://localhost:3000,https://app.example.com
# Comma-separated list of allowed origins

# Application Configuration
ENVIRONMENT=development
# Options: development, staging, production

# Logging (optional)
LOG_LEVEL=INFO
# Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
```

### Configuration Loading (Pydantic BaseSettings)

**Pattern** (conceptual):
```python
# config.py
from pydantic import BaseSettings, SecretStr

class Settings(BaseSettings):
    database_url: str
    jwt_secret: SecretStr
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 30
    api_cors_origins: str
    environment: str = "development"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"

settings = Settings()
```

**Validation**:
- Missing required vars → Application fails to start with clear error
- Invalid types → Pydantic validation error
- Secrets never logged (SecretStr type)

---

## Error Handling Strategy

### Domain Exceptions

**Custom Exception Classes** (services/exceptions.py):
```python
# Conceptual
class TaskNotFoundError(Exception):
    def __init__(self, task_id: int):
        self.task_id = task_id
        super().__init__(f"Task {task_id} not found")

class TaskForbiddenError(Exception):
    def __init__(self, task_id: int):
        self.task_id = task_id
        super().__init__(f"Access to task {task_id} forbidden")

class ValidationError(Exception):
    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")
```

### Exception to HTTP Mapping

**FastAPI Exception Handlers** (api/errors.py):
```python
# Conceptual
@app.exception_handler(TaskNotFoundError)
async def task_not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "error": {
                "code": "TASK_NOT_FOUND",
                "message": "Task not found",
                "details": {"task_id": exc.task_id}
            }
        }
    )

@app.exception_handler(TaskForbiddenError)
async def task_forbidden_handler(request, exc):
    return JSONResponse(
        status_code=403,
        content={
            "error": {
                "code": "FORBIDDEN",
                "message": "You do not have permission to access this task",
                "details": {"task_id": exc.task_id}
            }
        }
    )
```

---

## Testing Strategy

### Unit Tests (tests/unit/)

**Target**: Service layer business logic

**Approach**:
- Mock database session
- Test business rules in isolation
- Test validation logic
- Test edge cases

**Example Tests**:
- `test_create_task_validates_title_length()`
- `test_get_tasks_filters_by_user_id()`
- `test_update_task_raises_forbidden_for_other_user()`
- `test_delete_task_raises_not_found_for_nonexistent()`

---

### Integration Tests (tests/integration/)

**Target**: Full request/response cycle with database

**Approach**:
- Use test database (in-memory SQLite or Neon test branch)
- Use FastAPI TestClient
- Mock JWT authentication via dependency override
- Test complete workflows

**Example Tests**:
- `test_create_task_endpoint_returns_201()`
- `test_list_tasks_pagination_works()`
- `test_unauthorized_request_returns_401()`
- `test_cross_user_access_returns_404()`

---

### Contract Tests (tests/contract/)

**Target**: OpenAPI schema compliance

**Approach**:
- Validate responses match OpenAPI spec
- Use schemathesis or openapi-spec-validator
- Test all endpoints against contract

**Example Tests**:
- `test_all_endpoints_match_openapi_schema()`
- `test_error_responses_follow_spec()`

---

## Database Migration Strategy

### Alembic Configuration

**Initial Setup**:
1. Initialize Alembic: `alembic init database/migrations`
2. Configure `alembic.ini` with DATABASE_URL
3. Create initial migration from SQLModel models
4. Review autogenerated migration
5. Apply migration to database

**Migration Workflow**:
```
1. Modify SQLModel model (add field, change constraint)
2. Generate migration: alembic revision --autogenerate -m "description"
3. Review migration in database/migrations/versions/
4. Edit if needed (add data migration, custom SQL)
5. Test migration: alembic upgrade head (on test DB)
6. Commit migration file to version control
7. Deploy: alembic upgrade head (on production DB)
```

**Rollback**:
```
alembic downgrade -1   # Rollback one migration
alembic downgrade <revision>  # Rollback to specific version
```

---

## Next Steps

This plan document is complete. The following artifacts have been generated:

✅ **Phase 0 Complete**: `research.md` - All technology decisions documented
✅ **Phase 1 Complete**: `data-model.md` - Entity definitions and relationships
✅ **Phase 1 Complete**: `contracts/openapi.yaml` - Complete API specification
✅ **Phase 1 Complete**: `quickstart.md` - Architecture overview and dev guide
✅ **Phase 1 Complete**: `plan.md` - This document

**Ready for Phase 2**: Run `/sp.tasks` to generate implementation task checklist (`tasks.md`)

**Implementation phases will follow**:
1. Setup environment and dependencies
2. Database layer (SQLModel models, Alembic migrations)
3. Service layer (TaskService with business logic)
4. API layer (routes, dependencies, error handlers)
5. Testing (unit, integration, contract)
6. Documentation and deployment preparation

All design adheres to the Phase II Backend Constitution v1.0.0 and satisfies functional requirements from spec.md.
