# Phase II Backend API - Hackathon II Todo Application

**Feature Branch**: `002-phase2-backend-api`
**Version**: 1.0.0
**Status**: Implementation in progress

Production-grade multi-user todo task management backend with JWT authentication, built with FastAPI, SQLModel, and Neon PostgreSQL.

## Overview

This backend API provides secure, multi-tenant task management capabilities with:

- **JWT Authentication**: All endpoints require valid authentication tokens
- **Multi-Tenant Isolation**: Strict user data separation enforced at service layer
- **RESTful API Design**: Clean, versioned endpoints under `/api/v1`
- **Clean Architecture**: Layered separation (API → Services → Models → Database)
- **PostgreSQL Persistence**: Serverless Neon PostgreSQL with connection pooling
- **Type Safety**: SQLModel and Pydantic for runtime validation

## Tech Stack

- **Python**: 3.13+
- **Framework**: FastAPI 0.115+
- **ORM**: SQLModel 0.0.22+
- **Database**: Neon PostgreSQL (serverless)
- **Auth**: python-jose for JWT validation
- **Migrations**: Alembic
- **Testing**: pytest, pytest-asyncio, httpx

## Prerequisites

- Python 3.13 or higher
- PostgreSQL database (Neon recommended)
- pip or uv for dependency management

## Quick Start

### 1. Install Dependencies

```bash
# Using pip
pip install -e .
pip install -e ".[dev]"  # Include development dependencies

# Or using uv (faster)
uv pip install -e .
uv pip install -e ".[dev]"
```

### 2. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your actual values
# REQUIRED:
#   - DATABASE_URL: Your Neon PostgreSQL connection string
#   - JWT_SECRET: Generate with: openssl rand -hex 32
```

### 3. Generate and Run Database Migrations

```bash
# Generate initial migration (creates Task table)
# SP-T085: This creates the initial schema based on Task SQLModel
export DATABASE_URL="your-neon-postgres-connection-string"
cd backend
alembic revision --autogenerate -m "Initial Task table"

# SP-T086: Review the generated migration file
# Check backend/alembic/versions/*.py to verify schema correctness

# SP-T087: Apply migrations to create database schema
alembic upgrade head
```

**Note**: The Alembic configuration (SP-T082-T084) has been completed:
- Alembic initialized with migrations in `backend/alembic/`
- `alembic.ini` configured to read DATABASE_URL from environment
- `env.py` updated to import Task model for autogenerate support

### 4. Start Development Server

```bash
# Run with uvicorn
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Server will start at: http://localhost:8000
# API docs available at: http://localhost:8000/docs
```

## Project Structure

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
│   ├── unit/                    # Unit tests (service layer)
│   ├── integration/             # Integration tests (API endpoints)
│   └── contract/                # Contract tests (OpenAPI compliance)
│
├── .env.example                 # Environment variable template
├── .env                         # Your environment config (git-ignored)
├── .gitignore
├── alembic.ini                  # Alembic configuration
├── pyproject.toml               # Python project definition
└── README.md                    # This file
```

## API Endpoints

All endpoints require JWT authentication via `Authorization: Bearer <token>` header.

### Base URL

- Development: `http://localhost:8000/api/v1`
- Production: `https://api.example.com/api/v1`

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/tasks` | Create a new task |
| `GET` | `/tasks` | List all user's tasks (paginated, filterable) |
| `GET` | `/tasks/{task_id}` | Get a specific task |
| `PATCH` | `/tasks/{task_id}` | Update a task (partial) |
| `DELETE` | `/tasks/{task_id}` | Delete a task |

### Example Request

```bash
# Create a task
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project report",
    "description": "Finish Q4 report by Friday"
  }'
```

### API Documentation

Interactive API documentation is automatically generated by FastAPI:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## Environment Variables

See `.env.example` for full list. Key variables:

### Required

- `DATABASE_URL`: PostgreSQL connection string (Neon serverless)
- `JWT_SECRET`: Secret key for JWT validation (min 32 characters)

### Optional

- `JWT_ALGORITHM`: JWT signing algorithm (default: `HS256`)
- `JWT_EXPIRATION_MINUTES`: Token expiration time (default: `30`)
- `API_CORS_ORIGINS`: Comma-separated allowed origins
- `ENVIRONMENT`: `development`, `staging`, or `production`
- `LOG_LEVEL`: Logging level (default: `INFO`)

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_task_service.py

# Run integration tests only
pytest tests/integration/
```

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# View migration history
alembic history
```

### Code Quality

```bash
# Run linter
ruff check src/

# Auto-fix issues
ruff check --fix src/

# Format code
ruff format src/
```

## Architecture

### Clean Architecture Layers

```
┌─────────────────────────────────────────┐
│  API Layer (FastAPI Routes)            │
│  - HTTP request/response handling       │
│  - JWT validation via dependencies      │
│  - Request validation (Pydantic)        │
└────────────────┬────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│  Service Layer (Business Logic)        │
│  - Task CRUD operations                 │
│  - User isolation enforcement           │
│  - Domain validation rules              │
└────────────────┬────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│  Data Layer (SQLModel ORM)              │
│  - Task model (database schema)         │
│  - Database session management          │
│  - Query execution                      │
└────────────────┬────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│  Neon PostgreSQL Database               │
│  - Task storage with user_id isolation  │
│  - Auto-increment IDs                   │
│  - Timestamp management                 │
└─────────────────────────────────────────┘
```

### Multi-Tenant Isolation

**Every request is user-scoped:**
- JWT token contains `user_id` claim
- All database queries filter by `user_id`
- Users can ONLY access their own tasks
- Service layer enforces ownership at all times

### Authentication Flow

```
Client Request → JWT Validation (Dependency) → Extract user_id
                                               ↓
Route Handler → Service Layer (with user_id) → Database Query (WHERE user_id = X)
```

## Security

- All endpoints require valid JWT authentication
- Secrets must be loaded from environment variables
- User data isolation enforced at service layer (defense in depth)
- Input validation on all user-provided data
- No sensitive information exposed in error responses
- PostgreSQL connection uses SSL

## Performance

- Target: <500ms p95 response time for individual operations
- Supports 100+ concurrent authenticated users
- Efficient pagination for large task collections
- Connection pooling configured for Neon serverless

## Troubleshooting

### Common Issues

**Database connection fails:**
- Verify `DATABASE_URL` in `.env` is correct
- Check Neon database is active and accessible
- Ensure `?sslmode=require` is in connection string

**JWT authentication errors:**
- Verify `JWT_SECRET` is set and matches token issuer
- Check token is not expired (default 30 minutes)
- Ensure `Authorization: Bearer <token>` header format

**Import errors:**
- Run `pip install -e .` to install package in editable mode
- Verify Python version is 3.13+

## Constitutional Compliance

This backend strictly follows all 8 constitutional principles:

✅ Spec-Driven Development
✅ RESTful API Design
✅ JWT Authentication
✅ Multi-Tenant Isolation
✅ Clean Architecture
✅ SQLModel-Only Data Access
✅ Structured Error Handling
✅ Environment-Based Configuration

## Contributing

1. Follow the task list in `specs/002-phase2-backend-api/tasks.md`
2. Reference task IDs in code comments (e.g., `# SP-T019`)
3. Maintain clean architecture separation
4. Write tests for new functionality
5. Update API documentation as needed

## License

Proprietary - Hackathon II Todo Application

## Support

For issues or questions, refer to:
- API Specification: `specs/002-phase2-backend-api/spec.md`
- Implementation Plan: `specs/002-phase2-backend-api/plan.md`
- Architecture Guide: `specs/002-phase2-backend-api/quickstart.md`
