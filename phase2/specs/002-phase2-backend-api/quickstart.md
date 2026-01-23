# Phase II Backend API - Quick Start Guide

**Feature**: Phase II Backend API
**Branch**: `002-phase2-backend-api`
**Date**: 2026-01-08

## Overview

This quick start guide provides a high-level overview of the Phase II Backend API architecture, key concepts, and development workflow. It serves as an entry point for developers working on implementation.

## Architecture Summary

The Phase II Backend API follows a **Clean Architecture** pattern with strict layer separation:

```
┌─────────────────────────────────────────────────────┐
│                  API Layer (Routes)                  │
│  - HTTP request/response handling                    │
│  - JWT validation via dependencies                   │
│  - Request validation (Pydantic)                     │
│  - Error response formatting                         │
└───────────────────┬─────────────────────────────────┘
                    │
                    ↓
┌─────────────────────────────────────────────────────┐
│            Service Layer (Business Logic)            │
│  - Task CRUD operations                              │
│  - User isolation enforcement                        │
│  - Domain validation rules                           │
│  - Exception raising (domain exceptions)             │
└───────────────────┬─────────────────────────────────┘
                    │
                    ↓
┌─────────────────────────────────────────────────────┐
│              Data Layer (SQLModel ORM)               │
│  - Task model (database schema)                      │
│  - Database session management                       │
│  - Query execution via SQLModel                      │
│  - Constraint enforcement                            │
└───────────────────┬─────────────────────────────────┘
                    │
                    ↓
┌─────────────────────────────────────────────────────┐
│            Neon PostgreSQL Database                  │
│  - Task storage with user_id isolation               │
│  - Auto-increment IDs                                │
│  - Timestamp management                              │
└─────────────────────────────────────────────────────┘
```

---

## Core Concepts

### 1. Multi-Tenant Isolation

**Every request is user-scoped**:
- JWT token contains `user_id` claim
- All database queries filter by `user_id`
- Users can ONLY access their own tasks
- Service layer enforces ownership at all times

### 2. Authentication Flow

```
Client Request
   ↓
[Authorization: Bearer <JWT>]
   ↓
FastAPI Dependency: validate_jwt()
   ↓ (extracts user_id)
Route Handler: create_task(user_id: str)
   ↓
Service Layer: TaskService.create(user_id, task_data)
   ↓
Database: INSERT task WHERE user_id = <user_id>
```

### 3. Clean Architecture Layers

| Layer | Responsibility | Does NOT Do |
|-------|---------------|-------------|
| **Routes** | Receive HTTP, validate request, call service, format response | Business logic, direct DB access |
| **Services** | Execute business logic, enforce rules, manage transactions | HTTP concerns, HTML rendering |
| **Models** | Define database schema, validation rules | Business logic, HTTP logic |
| **Database** | Persist data, enforce constraints | Application logic |

---

## Project Structure (Proposed)

Based on the research and data model, the backend will use this structure:

```
backend/
├── src/
│   ├── main.py                  # FastAPI application entry point
│   ├── config.py                # Pydantic Settings (env vars)
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py          # SQLModel table models
│   │   └── schemas.py           # Pydantic request/response models
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── task_service.py      # Task business logic
│   │   └── exceptions.py        # Domain exceptions
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── dependencies.py      # Auth dependency, DB session
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── router.py        # v1 API router aggregator
│   │   │   └── tasks.py         # Task endpoints
│   │   └── errors.py            # Exception handlers
│   │
│   └── database/
│       ├── __init__.py
│       ├── connection.py        # Database engine, session factory
│       └── migrations/          # Alembic migrations
│           └── versions/
│
├── tests/
│   ├── unit/
│   │   ├── test_task_service.py
│   │   └── test_validators.py
│   ├── integration/
│   │   ├── test_task_endpoints.py
│   │   └── test_database.py
│   └── contract/
│       └── test_openapi_compliance.py
│
├── .env.example                 # Example environment variables
├── alembic.ini                  # Alembic configuration
├── pyproject.toml               # Python dependencies
└── README.md                    # Project README
```

---

## API Endpoints

All endpoints are under `/api/v1` and require JWT authentication.

| Method | Path | Purpose | Auth Required |
|--------|------|---------|---------------|
| POST | `/api/v1/tasks` | Create task | Yes |
| GET | `/api/v1/tasks` | List tasks (paginated, filterable) | Yes |
| GET | `/api/v1/tasks/{task_id}` | Get single task | Yes |
| PATCH | `/api/v1/tasks/{task_id}` | Update task (partial) | Yes |
| DELETE | `/api/v1/tasks/{task_id}` | Delete task | Yes |

**OpenAPI Specification**: See `contracts/openapi.yaml` for complete API documentation.

---

## Request Lifecycle Example

### Example: Create Task

**1. Client Request**:
```http
POST /api/v1/tasks HTTP/1.1
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "title": "Complete project report",
  "description": "Finish Q4 report by Friday"
}
```

**2. FastAPI Processing**:
- **Middleware**: CORS validation
- **Dependency**: `validate_jwt()` → extracts `user_id = "user_abc123"`
- **Route Handler**: Validates request body against `TaskCreateRequest` schema
- **Service Call**: `TaskService.create(user_id="user_abc123", title="...", description="...")`

**3. Service Layer**:
- Validates title length (1-500 chars)
- Validates description length (max 2000 chars)
- Creates Task object with `user_id`, `title`, `description`, `completed=false`
- Saves to database via SQLModel

**4. Database**:
- Inserts task with auto-generated `id`, `created_at`, `updated_at`
- Returns task object

**5. Response**:
```json
{
  "id": 123,
  "user_id": "user_abc123",
  "title": "Complete project report",
  "description": "Finish Q4 report by Friday",
  "completed": false,
  "created_at": "2026-01-08T10:30:00Z",
  "updated_at": "2026-01-08T10:30:00Z"
}
```

---

## Key Design Decisions

### 1. JWT Validation (FastAPI Dependency)

**Pattern**: Dependency Injection
```python
# Conceptual - not actual code
async def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
    # Validate JWT signature, expiration
    # Extract user_id from claims
    # Return user_id or raise UnauthorizedError
```

**Usage in Routes**:
```python
# Conceptual
@router.post("/tasks")
async def create_task(
    task_data: TaskCreateRequest,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # user_id is automatically injected from JWT
    # Route calls service with user_id
```

---

### 2. User Isolation (Service Layer)

**Pattern**: Always filter by user_id
```python
# Conceptual
class TaskService:
    def get_tasks(user_id: str, page: int, page_size: int):
        # Query MUST include user_id filter
        query = select(Task).where(Task.user_id == user_id)
        # Add pagination
        # Return results
```

---

### 3. Error Handling (Exception Mapping)

**Pattern**: Domain Exceptions → HTTP Responses

**Service Layer** raises domain exceptions:
```python
# Conceptual
class TaskNotFoundError(Exception):
    pass

class ForbiddenError(Exception):
    pass
```

**FastAPI Exception Handlers** map to HTTP:
```python
# Conceptual
@app.exception_handler(TaskNotFoundError)
async def task_not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": {"code": "TASK_NOT_FOUND", "message": "Task not found"}}
    )
```

---

### 4. Database Session (Dependency Injection)

**Pattern**: Session per request
```python
# Conceptual
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**Usage**:
```python
# Conceptual
@router.get("/tasks")
async def list_tasks(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # db session automatically managed
    # Committed/rolled back automatically
```

---

## Environment Configuration

Required environment variables (see `.env.example`):

```env
# Database
DATABASE_URL=postgresql://user:password@host:5432/dbname

# JWT
JWT_SECRET=<256-bit-random-key>
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=30

# CORS
API_CORS_ORIGINS=http://localhost:3000,https://app.example.com

# Environment
ENVIRONMENT=development
```

**Loading Configuration**:
```python
# Conceptual
from pydantic import BaseSettings

class Settings(BaseSettings):
    database_url: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    environment: str = "development"

    class Config:
        env_file = ".env"
```

---

## Testing Strategy

### Unit Tests
- **Target**: Service layer business logic
- **Isolation**: Mock database, no HTTP
- **Focus**: Validation rules, business logic, edge cases

### Integration Tests
- **Target**: Full request/response cycle
- **Isolation**: Test database (in-memory or separate DB)
- **Focus**: API contracts, authentication, authorization, pagination

### Contract Tests
- **Target**: OpenAPI compliance
- **Isolation**: Running application
- **Focus**: Request/response schemas match OpenAPI spec

---

## Development Workflow

### Phase 1: Setup
1. Set up Python 3.13+ environment
2. Install dependencies (FastAPI, SQLModel, Alembic, pytest, etc.)
3. Configure environment variables
4. Create database connection
5. Initialize Alembic for migrations

### Phase 2: Database Layer
1. Define SQLModel Task model
2. Create initial Alembic migration
3. Apply migration to test database
4. Write database connection and session management

### Phase 3: Service Layer
1. Implement `TaskService` with CRUD methods
2. Enforce user_id filtering in all queries
3. Implement domain exceptions
4. Write unit tests for service layer

### Phase 4: API Layer
1. Create JWT validation dependency
2. Implement task routes (create, list, get, update, delete)
3. Wire up exception handlers
4. Write integration tests

### Phase 5: Configuration & Deployment Prep
1. Implement Pydantic Settings
2. Add CORS middleware
3. Add logging middleware
4. Generate OpenAPI documentation
5. Write README and API documentation

---

## Next Steps

After reviewing this quickstart:
1. Review `research.md` for detailed technology decisions
2. Review `data-model.md` for entity definitions and relationships
3. Review `contracts/openapi.yaml` for complete API specification
4. Proceed to `tasks.md` (generated by `/sp.tasks`) for implementation checklist
5. Begin implementation following the clean architecture pattern

---

## Constitutional Compliance Checklist

This architecture aligns with all constitutional principles:

- ✅ **Spec-Driven Development**: Plan derived from spec.md
- ✅ **RESTful API Design**: `/api/v1` versioning, semantic HTTP methods
- ✅ **JWT Authentication**: Required on all endpoints, Better Auth compatible
- ✅ **Multi-Tenant Isolation**: user_id filtering at service layer
- ✅ **Clean Architecture**: Routes/Services/Models/Database separation
- ✅ **SQLModel-Only**: All data access via SQLModel ORM
- ✅ **Structured Error Handling**: Consistent error response format
- ✅ **Environment Config**: All secrets from environment variables

Ready for implementation phase via `/sp.tasks`.
