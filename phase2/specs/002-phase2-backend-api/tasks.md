---
description: "Implementation task list for Phase II Backend API"
---

# Tasks: Phase II Backend API

**Input**: Design documents from `/specs/002-phase2-backend-api/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/openapi.yaml

**Tests**: Tests are OPTIONAL and NOT explicitly required in the specification. They are included here as best practice but can be skipped if time-constrained.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story. After foundational setup, user stories can be implemented in parallel or sequentially by priority (P1 → P2 → P3).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

This is a web application backend. All paths use `backend/` prefix as defined in plan.md.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create backend project structure with src/ and tests/ directories
- [X] T002 Initialize Python 3.13+ project with pyproject.toml (dependencies: fastapi, sqlmodel, uvicorn, python-jose, alembic, pytest, pytest-asyncio, httpx)
- [X] T003 [P] Create .env.example with DATABASE_URL, JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRATION_MINUTES, API_CORS_ORIGINS, ENVIRONMENT placeholders
- [X] T004 [P] Create .gitignore for Python (include .env, __pycache__, .pytest_cache, *.pyc, venv/)
- [X] T005 [P] Create backend/README.md with project overview and setup instructions

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T006 Create backend/src/config.py with Pydantic BaseSettings for environment variables
- [X] T007 Create backend/src/database/connection.py with SQLModel engine and sessionmaker for Neon PostgreSQL
- [X] T008 [P] Create backend/src/models/__init__.py with exports
- [X] T009 [P] Create backend/src/services/__init__.py with exports
- [X] T010 [P] Create backend/src/api/__init__.py with exports
- [X] T011 Create backend/src/services/exceptions.py with domain exceptions (TaskNotFoundError, ForbiddenError, UnauthorizedError, ValidationError)
- [X] T012 Create backend/src/api/dependencies.py with get_db() session dependency
- [X] T013 Create backend/src/api/dependencies.py with get_current_user() JWT validation dependency using python-jose
- [X] T014 Create backend/src/api/errors.py with FastAPI exception handlers mapping domain exceptions to HTTP responses
- [X] T015 Create backend/src/main.py with FastAPI app initialization, CORS middleware, error handlers, and health check endpoint

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Authenticated User Creates New Task (Priority: P1) 🎯 MVP

**Goal**: Enable authenticated users to create tasks with title and optional description

**Independent Test**: Authenticate user, submit task creation request, verify task appears in user's task list with correct attributes

### Tests for User Story 1 (OPTIONAL - best practice) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T016 [P] [US1] Create tests/unit/test_task_service.py with test_create_task_success test (mock DB session)
- [ ] T017 [P] [US1] Create tests/integration/test_task_endpoints.py with test_create_task_authenticated integration test
- [ ] T018 [P] [US1] Create tests/integration/test_task_endpoints.py with test_create_task_missing_title validation test

### Implementation for User Story 1

- [X] T019 [P] [US1] Create backend/src/models/database.py with Task SQLModel (table=True) including id, user_id, title, description, completed, created_at, updated_at
- [X] T020 [P] [US1] Create backend/src/models/schemas.py with TaskCreateRequest Pydantic model (title: str, description: Optional[str])
- [X] T021 [P] [US1] Create backend/src/models/schemas.py with TaskResponse Pydantic model (all Task fields)
- [X] T022 [US1] Create backend/src/services/task_service.py with TaskService.create_task(user_id, title, description) method enforcing user_id association and validation
- [X] T023 [US1] Create backend/src/api/v1/tasks.py with POST /api/v1/tasks endpoint calling TaskService.create_task()
- [X] T024 [US1] Wire POST /api/v1/tasks endpoint in backend/src/main.py with JWT dependency and DB session dependency
- [X] T025 [US1] Add title length validation (1-500 chars) in backend/src/services/task_service.py
- [X] T026 [US1] Add description length validation (max 2000 chars) in backend/src/services/task_service.py

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Authenticated User Retrieves Their Tasks (Priority: P1) 🎯 MVP

**Goal**: Enable authenticated users to view all their tasks with pagination and user isolation

**Independent Test**: Authenticate user, create several tasks for that user, request task list, verify all created tasks returned and belong only to that user

### Tests for User Story 2 (OPTIONAL - best practice) ⚠️

- [ ] T027 [P] [US2] Add test_get_tasks_success to tests/unit/test_task_service.py
- [ ] T028 [P] [US2] Add test_get_tasks_pagination to tests/unit/test_task_service.py
- [ ] T029 [P] [US2] Add test_list_tasks_authenticated to tests/integration/test_task_endpoints.py with multi-user isolation verification

### Implementation for User Story 2

- [X] T030 [P] [US2] Create backend/src/models/schemas.py with PaginationMetadata Pydantic model (total_count, page, page_size, total_pages)
- [X] T031 [P] [US2] Create backend/src/models/schemas.py with TaskListResponse Pydantic model (tasks: List[TaskResponse], pagination: PaginationMetadata)
- [X] T032 [US2] Add TaskService.get_tasks(user_id, page, page_size, completed_filter) method in backend/src/services/task_service.py with user_id filtering
- [X] T033 [US2] Implement pagination logic in TaskService.get_tasks() with offset calculation and total count
- [X] T034 [US2] Create backend/src/api/v1/tasks.py with GET /api/v1/tasks endpoint with query params (page, page_size, completed)
- [X] T035 [US2] Wire GET /api/v1/tasks endpoint in backend/src/main.py with JWT dependency
- [X] T036 [US2] Add query parameter validation (page >= 1, 1 <= page_size <= 100) in backend/src/api/v1/tasks.py

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently (MVP complete: create + list tasks)

---

## Phase 5: User Story 7 - User Authentication Required for All Operations (Priority: P1) 🎯 MVP

**Goal**: Ensure all task operations require valid JWT authentication (security foundation)

**Independent Test**: Attempt to access any task endpoint without JWT, with invalid JWT, or with expired JWT - verify all requests rejected with 401

### Tests for User Story 7 (OPTIONAL - best practice) ⚠️

- [ ] T037 [P] [US7] Add test_missing_jwt_returns_401 to tests/integration/test_task_endpoints.py for all endpoints
- [ ] T038 [P] [US7] Add test_invalid_jwt_returns_401 to tests/integration/test_task_endpoints.py
- [ ] T039 [P] [US7] Add test_expired_jwt_returns_401 to tests/integration/test_task_endpoints.py

### Implementation for User Story 7

- [X] T040 [US7] Enhance get_current_user() dependency in backend/src/api/dependencies.py with JWT signature validation
- [X] T041 [US7] Add JWT expiration validation in get_current_user() dependency
- [X] T042 [US7] Add user_id claim extraction in get_current_user() dependency
- [X] T043 [US7] Ensure all existing endpoints (POST /tasks, GET /tasks) use Depends(get_current_user) for authentication
- [X] T044 [US7] Add UnauthorizedError exception handler mapping in backend/src/api/errors.py returning 401 with error format

**Checkpoint**: MVP security complete - all endpoints now require authentication

---

## Phase 6: User Story 3 - Authenticated User Retrieves Single Task (Priority: P2)

**Goal**: Enable authenticated users to retrieve details of a specific task by ID

**Independent Test**: Authenticate user, create task, note its ID, request that specific task by ID, verify returned task matches created task

### Tests for User Story 3 (OPTIONAL - best practice) ⚠️

- [ ] T045 [P] [US3] Add test_get_task_by_id_success to tests/unit/test_task_service.py
- [ ] T046 [P] [US3] Add test_get_task_by_id_not_found to tests/unit/test_task_service.py
- [ ] T047 [P] [US3] Add test_get_single_task_authenticated to tests/integration/test_task_endpoints.py
- [ ] T048 [P] [US3] Add test_get_single_task_not_owned_returns_404 to tests/integration/test_task_endpoints.py (cross-user access prevention)

### Implementation for User Story 3

- [X] T049 [US3] Add TaskService.get_task_by_id(user_id, task_id) method in backend/src/services/task_service.py with user_id filtering
- [X] T050 [US3] Add TaskNotFoundError exception raising in TaskService.get_task_by_id() when task not found or not owned
- [X] T051 [US3] Create backend/src/api/v1/tasks.py with GET /api/v1/tasks/{task_id} endpoint calling TaskService.get_task_by_id()
- [X] T052 [US3] Wire GET /api/v1/tasks/{task_id} endpoint in backend/src/main.py
- [X] T053 [US3] Add TaskNotFoundError exception handler mapping in backend/src/api/errors.py returning 404 with error format

**Checkpoint**: At this point, User Stories 1, 2, 3, and 7 should all work independently

---

## Phase 7: User Story 4 - Authenticated User Updates Task (Priority: P2)

**Goal**: Enable authenticated users to update their task's title, description, or completion status

**Independent Test**: Authenticate user, create task, submit update request with changed attributes, verify task reflects updates

### Tests for User Story 4 (OPTIONAL - best practice) ⚠️

- [ ] T054 [P] [US4] Add test_update_task_success to tests/unit/test_task_service.py
- [ ] T055 [P] [US4] Add test_update_task_ownership_check to tests/unit/test_task_service.py
- [ ] T056 [P] [US4] Add test_update_task_authenticated to tests/integration/test_task_endpoints.py
- [ ] T057 [P] [US4] Add test_update_task_not_owned_returns_403 to tests/integration/test_task_endpoints.py

### Implementation for User Story 4

- [X] T058 [P] [US4] Create backend/src/models/schemas.py with TaskUpdateRequest Pydantic model (title: Optional[str], description: Optional[str], completed: Optional[bool])
- [X] T059 [US4] Add TaskService.update_task(user_id, task_id, updates) method in backend/src/services/task_service.py with ownership verification
- [X] T060 [US4] Add ForbiddenError exception raising in TaskService.update_task() when task exists but not owned
- [X] T061 [US4] Add validation in TaskService.update_task() requiring at least one field provided
- [X] T062 [US4] Add updated_at timestamp update in TaskService.update_task()
- [X] T063 [US4] Create backend/src/api/v1/tasks.py with PATCH /api/v1/tasks/{task_id} endpoint calling TaskService.update_task()
- [X] T064 [US4] Wire PATCH /api/v1/tasks/{task_id} endpoint in backend/src/main.py
- [X] T065 [US4] Add ForbiddenError exception handler mapping in backend/src/api/errors.py returning 403 with error format

**Checkpoint**: At this point, User Stories 1-4 and 7 should all work independently

---

## Phase 8: User Story 5 - Authenticated User Deletes Task (Priority: P2)

**Goal**: Enable authenticated users to delete tasks that are no longer needed

**Independent Test**: Authenticate user, create task, delete that task, verify it no longer appears in task list or is retrievable

### Tests for User Story 5 (OPTIONAL - best practice) ⚠️

- [ ] T066 [P] [US5] Add test_delete_task_success to tests/unit/test_task_service.py
- [ ] T067 [P] [US5] Add test_delete_task_ownership_check to tests/unit/test_task_service.py
- [ ] T068 [P] [US5] Add test_delete_task_authenticated to tests/integration/test_task_endpoints.py
- [ ] T069 [P] [US5] Add test_delete_task_not_owned_returns_403 to tests/integration/test_task_endpoints.py

### Implementation for User Story 5

- [X] T070 [US5] Add TaskService.delete_task(user_id, task_id) method in backend/src/services/task_service.py with ownership verification
- [X] T071 [US5] Add ForbiddenError exception raising in TaskService.delete_task() when task exists but not owned
- [X] T072 [US5] Implement hard delete (permanent removal) in TaskService.delete_task()
- [X] T073 [US5] Create backend/src/api/v1/tasks.py with DELETE /api/v1/tasks/{task_id} endpoint calling TaskService.delete_task()
- [X] T074 [US5] Wire DELETE /api/v1/tasks/{task_id} endpoint in backend/src/main.py
- [X] T075 [US5] Ensure DELETE endpoint returns 204 No Content on success

**Checkpoint**: At this point, User Stories 1-5 and 7 should all work independently (full CRUD complete)

---

## Phase 9: User Story 6 - Authenticated User Filters Tasks by Status (Priority: P3)

**Goal**: Enable authenticated users to filter tasks by completion status (completed=true/false)

**Independent Test**: Authenticate user, create tasks with different completion statuses, request filtered lists, verify only matching tasks returned

### Tests for User Story 6 (OPTIONAL - best practice) ⚠️

- [ ] T076 [P] [US6] Add test_get_tasks_filter_completed to tests/unit/test_task_service.py
- [ ] T077 [P] [US6] Add test_get_tasks_filter_incomplete to tests/unit/test_task_service.py
- [ ] T078 [P] [US6] Add test_list_tasks_with_completed_filter to tests/integration/test_task_endpoints.py

### Implementation for User Story 6

- [X] T079 [US6] Enhance TaskService.get_tasks() completed_filter parameter logic in backend/src/services/task_service.py to filter by completed status
- [X] T080 [US6] Add completed query parameter handling in GET /api/v1/tasks endpoint in backend/src/api/v1/tasks.py
- [X] T081 [US6] Add boolean validation for completed query parameter in backend/src/api/v1/tasks.py

**Checkpoint**: All user stories (1-7) should now be independently functional

---

## Phase 10: Database Migrations & Persistence

**Purpose**: Set up Alembic migrations and initialize database schema

- [X] T082 Initialize Alembic in backend/ directory with alembic init alembic
- [X] T083 Configure backend/alembic.ini with sqlalchemy.url from environment variable
- [X] T084 Update backend/alembic/env.py to import Task model and configure target_metadata
- [ ] T085 Generate initial migration with alembic revision --autogenerate -m "Initial Task table" (requires DATABASE_URL)
- [ ] T086 Review generated migration in backend/alembic/versions/ and verify schema correctness (requires DATABASE_URL)
- [X] T087 Add migration instructions to backend/README.md (alembic upgrade head)

---

## Phase 11: Contract Testing & OpenAPI Validation (OPTIONAL - best practice)

**Purpose**: Ensure API implementation matches OpenAPI specification

- [ ] T088 [P] Create tests/contract/test_openapi_compliance.py with schema validation against contracts/openapi.yaml
- [ ] T089 [P] Add test_create_task_matches_openapi_schema to tests/contract/test_openapi_compliance.py
- [ ] T090 [P] Add test_list_tasks_matches_openapi_schema to tests/contract/test_openapi_compliance.py
- [ ] T091 [P] Add test_error_responses_match_openapi to tests/contract/test_openapi_compliance.py
- [ ] T092 Verify FastAPI auto-generated OpenAPI docs at /docs match contracts/openapi.yaml

---

## Phase 12: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T093 [P] Add structured logging (JSON format) in backend/src/main.py with request ID tracking
- [ ] T094 [P] Add error logging in all exception handlers in backend/src/api/errors.py
- [ ] T095 [P] Create backend/src/database/connection.py connection pooling configuration for Neon serverless
- [ ] T096 [P] Update backend/README.md with complete API documentation and usage examples
- [ ] T097 [P] Add API versioning documentation in backend/README.md
- [ ] T098 Validate all endpoints against constitution principles (checklist in quickstart.md)
- [ ] T099 Run complete integration test suite and ensure all tests pass
- [ ] T100 [P] Add deployment preparation checklist to backend/README.md (environment vars, database migrations, health checks)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup (Phase 1) completion - BLOCKS all user stories
- **User Stories P1 (Phases 3-5)**: All depend on Foundational (Phase 2) completion
  - US1 (Create Task) - Phase 3
  - US2 (Retrieve Tasks) - Phase 4
  - US7 (Authentication) - Phase 5
  - These 3 stories form the **MVP** and should be completed first
- **User Stories P2 (Phases 6-8)**: Depend on Foundational (Phase 2) completion
  - US3 (Single Task) - Phase 6
  - US4 (Update Task) - Phase 7
  - US5 (Delete Task) - Phase 8
  - Can start in parallel after Foundational OR wait for MVP completion
- **User Stories P3 (Phase 9)**: Depends on Foundational (Phase 2) completion
  - US6 (Filter Tasks) - Phase 9
  - Can start after Foundational but lowest priority
- **Database Migrations (Phase 10)**: Can start after Task model created (T019) but should complete before deployment
- **Contract Testing (Phase 11)**: Can start after endpoints implemented (parallel with user stories)
- **Polish (Phase 12)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1 - Create Task)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1 - Retrieve Tasks)**: Can start after Foundational (Phase 2) - Shares Task model with US1 but independently testable
- **User Story 7 (P1 - Authentication)**: Can start after Foundational (Phase 2) - Enhances security across all endpoints
- **User Story 3 (P2 - Single Task)**: Can start after Foundational (Phase 2) - Reuses Task model and service infrastructure
- **User Story 4 (P2 - Update Task)**: Can start after Foundational (Phase 2) - Extends TaskService with update logic
- **User Story 5 (P2 - Delete Task)**: Can start after Foundational (Phase 2) - Extends TaskService with delete logic
- **User Story 6 (P3 - Filter Tasks)**: Depends on US2 (Retrieve Tasks) implementation - Enhances existing GET /tasks endpoint

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services (T019-T021 before T022)
- Services before endpoints (T022 before T023)
- Core implementation before edge cases
- Story complete before moving to next priority

### Parallel Opportunities

**Phase 1 (Setup)**: Tasks T003, T004, T005 marked [P] can run in parallel

**Phase 2 (Foundational)**: Tasks T008, T009, T010 marked [P] can run in parallel

**After Foundational Phase Completes**:
- **MVP Parallel**: User Stories 1, 2, 7 can be worked on in parallel by different developers
- **P2 Parallel**: User Stories 3, 4, 5 can be worked on in parallel after MVP
- **Tests within stories**: All test tasks marked [P] can run in parallel
- **Models within stories**: Tasks T019, T020, T021 (US1 models) can run in parallel

**Phase 11 (Contract Testing)**: All contract tests marked [P] can run in parallel

**Phase 12 (Polish)**: Tasks T093, T094, T095, T096, T097, T100 marked [P] can run in parallel

---

## Implementation Strategy

### MVP First (User Stories 1, 2, 7 Only)

1. Complete Phase 1: Setup (T001-T005)
2. Complete Phase 2: Foundational (T006-T015) - CRITICAL - blocks all stories
3. Complete Phase 3: User Story 1 - Create Task (T016-T026)
4. Complete Phase 4: User Story 2 - Retrieve Tasks (T027-T036)
5. Complete Phase 5: User Story 7 - Authentication (T037-T044)
6. Complete Phase 10: Database Migrations (T082-T087)
7. **STOP and VALIDATE**: Test all MVP stories independently
8. Deploy/demo if ready

**MVP Delivers**: Authenticated users can create and view their tasks with full security

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (Create) → Test independently → Deploy (Basic MVP!)
3. Add User Story 2 (List) → Test independently → Deploy (Usable MVP!)
4. Add User Story 7 (Auth) → Test independently → Deploy (Secure MVP!)
5. Add User Story 3 (Get Single) → Test independently → Deploy
6. Add User Story 4 (Update) → Test independently → Deploy
7. Add User Story 5 (Delete) → Test independently → Deploy (Full CRUD!)
8. Add User Story 6 (Filter) → Test independently → Deploy
9. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers after Foundational phase completion:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - **Developer A**: User Story 1 (Create Task) - Phase 3
   - **Developer B**: User Story 2 (Retrieve Tasks) - Phase 4
   - **Developer C**: User Story 7 (Authentication) - Phase 5
3. MVP Integration: Merge all P1 stories, test together
4. Next iteration:
   - **Developer A**: User Story 3 (Single Task) - Phase 6
   - **Developer B**: User Story 4 (Update Task) - Phase 7
   - **Developer C**: User Story 5 (Delete Task) - Phase 8
5. Final iteration:
   - **Developer A**: User Story 6 (Filter) - Phase 9
   - **Developer B**: Database Migrations - Phase 10
   - **Developer C**: Contract Testing - Phase 11
6. Team completes Polish together - Phase 12

---

## Notes

- **[P] tasks**: Can run in parallel (different files, no dependencies)
- **[Story] label**: Maps task to specific user story for traceability and independent testing
- **Tests are OPTIONAL**: Not explicitly required in spec but included as best practice
- Each user story should be independently completable and testable
- Verify tests fail before implementing (if writing tests)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- **Backend path prefix**: All file paths assume `backend/` as project root per plan.md
- **Constitution compliance**: All tasks align with 8 core principles from constitution.md
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence

---

## Success Validation Checklist

After completing all tasks, verify against success criteria from spec.md:

- [ ] **SC-001**: Authenticated users can create a task and see it in list within 2 seconds
- [ ] **SC-002**: System prevents cross-user data access (100% isolation verified in tests)
- [ ] **SC-003**: All operations return responses within 500ms under normal load (100 concurrent users)
- [ ] **SC-004**: System rejects 100% of invalid JWT tokens with appropriate errors
- [ ] **SC-005**: Users can complete full lifecycle (create, view, update, delete) without errors
- [ ] **SC-006**: Pagination handles up to 10,000 tasks per user without degradation
- [ ] **SC-007**: System maintains 99.9% uptime for task operations over 24 hours
- [ ] **SC-008**: All validation errors provide clear, actionable messages
- [ ] **SC-009**: Database maintains data consistency with zero data loss
- [ ] **SC-010**: System handles concurrent requests without data corruption
