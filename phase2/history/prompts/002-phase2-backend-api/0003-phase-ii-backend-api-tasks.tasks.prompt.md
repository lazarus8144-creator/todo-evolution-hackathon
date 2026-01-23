---
id: 0003
title: Phase II Backend API Tasks
stage: tasks
date: 2026-01-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: 002-phase2-backend-api
branch: 002-phase2-backend-api
user: kali
command: sp.tasks
labels: ["tasks", "backend", "implementation", "user-stories", "clean-architecture"]
links:
  spec: specs/002-phase2-backend-api/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/002-phase2-backend-api/tasks.md
tests:
  - N/A (planning documents)
---

## Prompt

You are a Senior Backend Implementation Planner.

Your task is to generate the SP Tasks file for Phase II (Backend) of Hackathon II – Todo Application, strictly based on the already approved SP Constitution, SP Specify, and SP Plan documents.

**Context**:
- Phase I (Console TODO app) is complete - we are now building Phase II (Backend API)
- Constitution established 8 non-negotiable principles (spec-driven, RESTful API, JWT auth, multi-tenant isolation, clean architecture, SQLModel-only, structured errors, env config)
- Specification defined 7 user stories with priorities (P1: US1, US2, US7 for MVP; P2: US3, US4, US5; P3: US6)
- Plan defined complete architecture with clean separation (API → Services → Models → Database)
- Tech stack: Python 3.13+, FastAPI, SQLModel, Neon PostgreSQL, JWT (python-jose), Alembic, pytest

**Requirements**:

1. **Task Format**: Each task MUST follow strict checkbox format:
   - `- [ ] T### [P?] [Story?] Description with file path`
   - Example: `- [ ] T019 [P] [US1] Create backend/src/models/database.py with Task SQLModel`
   - [P] = can run in parallel (different files, no dependencies)
   - [Story] = user story label (US1, US2, etc.) for traceability

2. **Organization by User Story**:
   - Phase 1: Setup (project scaffolding)
   - Phase 2: Foundational (BLOCKING - must complete before any user story)
   - Phase 3+: One phase per user story for independent implementation
   - Final Phase: Polish & cross-cutting concerns
   - Each user story phase must be independently testable

3. **User Story Mapping** (from spec.md):
   - **P1 Stories (MVP)**: US1 (Create Task), US2 (Retrieve Tasks), US7 (Authentication)
   - **P2 Stories**: US3 (Single Task), US4 (Update Task), US5 (Delete Task)
   - **P3 Stories**: US6 (Filter by Status)

4. **Task Categories** to cover:
   - Scaffolding (project structure, dependencies, .env.example, .gitignore)
   - Environment config (config.py with Pydantic BaseSettings)
   - Database setup (connection.py, session management, Alembic migrations)
   - Models (SQLModel Task table, Pydantic request/response schemas)
   - Authentication (JWT validation dependency, get_current_user())
   - CRUD APIs (5 endpoints: POST/GET/GET{id}/PATCH{id}/DELETE{id} /api/v1/tasks)
   - Authorization (user_id filtering, ownership checks in TaskService)
   - Error handling (domain exceptions, exception handlers, HTTP mapping)
   - Testing (OPTIONAL - unit/integration/contract tests not explicitly required)

5. **Tests are OPTIONAL**: The spec does NOT explicitly require tests. Include test tasks as best practice but clearly mark them OPTIONAL with warning emoji ⚠️.

6. **Dependencies & Parallel Execution**:
   - Setup tasks can run in parallel where marked [P]
   - Foundational phase BLOCKS all user stories
   - After Foundational: all user stories can run in parallel (if team capacity)
   - Within each story: tests before implementation, models before services, services before endpoints
   - Include "Dependencies & Execution Order" section showing:
     - Phase dependencies
     - User story dependencies
     - Parallel opportunities

7. **Implementation Strategies** section showing:
   - MVP First strategy (US1, US2, US7 only)
   - Incremental Delivery strategy (add stories one at a time)
   - Parallel Team Strategy (how multiple developers can work simultaneously)

8. **Validation**:
   - All 100 tasks must have unique IDs (T001-T100)
   - All tasks must specify exact file paths from plan.md structure (backend/src/...)
   - User story tasks must map to functional requirements from spec.md
   - Include Success Validation Checklist at end (10 success criteria from spec.md)

9. **Constitution Compliance**:
   - All tasks must align with 8 core principles
   - SQLModel-only for data access (no raw SQL)
   - JWT validation on all endpoints
   - Multi-tenant isolation via user_id filtering
   - Clean architecture separation enforced

**Deliverable**: Create `specs/002-phase2-backend-api/tasks.md` with:
- 100 atomic, executable tasks organized by user story
- Each task with unique ID, priority markers, user story labels, file paths
- Clear phase structure enabling independent story testing
- Dependency graph and parallel execution plan
- Implementation strategies for different team sizes
- Success validation checklist

## Response snapshot

Generated comprehensive task breakdown for Phase II Backend API implementation with 100 atomic tasks organized by user story phases.

**Task Organization**:

- **Phase 1: Setup** (T001-T005) - 5 tasks for project scaffolding
  - Project structure, pyproject.toml, .env.example, .gitignore, README.md

- **Phase 2: Foundational** (T006-T015) - 10 BLOCKING tasks
  - config.py, database connection, domain exceptions, JWT dependencies, error handlers, main.py
  - ⚠️ CRITICAL: Must complete before ANY user story work begins

- **Phase 3: User Story 1 - Create Task (P1 MVP)** (T016-T026) - 11 tasks
  - Optional tests (3): unit/integration tests for task creation
  - Implementation (8): Task SQLModel, Pydantic schemas, TaskService.create_task(), POST endpoint

- **Phase 4: User Story 2 - Retrieve Tasks (P1 MVP)** (T027-T036) - 10 tasks
  - Optional tests (3): unit/integration tests for listing and pagination
  - Implementation (7): pagination schemas, TaskService.get_tasks(), GET endpoint with filters

- **Phase 5: User Story 7 - Authentication (P1 MVP)** (T037-T044) - 8 tasks
  - Optional tests (3): JWT validation tests (missing, invalid, expired tokens)
  - Implementation (5): JWT signature/expiration validation, user_id extraction, 401 error handling

- **Phase 6: User Story 3 - Single Task (P2)** (T045-T053) - 9 tasks
  - Optional tests (4): unit/integration tests for single task retrieval
  - Implementation (5): TaskService.get_task_by_id(), GET{id} endpoint, 404 error handling

- **Phase 7: User Story 4 - Update Task (P2)** (T054-T065) - 12 tasks
  - Optional tests (4): unit/integration tests for updates and ownership
  - Implementation (8): TaskUpdateRequest schema, TaskService.update_task(), PATCH endpoint, 403 error handling

- **Phase 8: User Story 5 - Delete Task (P2)** (T066-T075) - 10 tasks
  - Optional tests (4): unit/integration tests for deletion and ownership
  - Implementation (6): TaskService.delete_task(), DELETE endpoint, 204 response, hard delete

- **Phase 9: User Story 6 - Filter Tasks (P3)** (T076-T081) - 6 tasks
  - Optional tests (3): unit/integration tests for status filtering
  - Implementation (3): Enhanced filter logic in get_tasks(), completed query param handling

- **Phase 10: Database Migrations** (T082-T087) - 6 tasks
  - Alembic initialization, alembic.ini configuration, initial migration generation

- **Phase 11: Contract Testing (OPTIONAL)** (T088-T092) - 5 tasks
  - OpenAPI compliance validation against contracts/openapi.yaml

- **Phase 12: Polish** (T093-T100) - 8 tasks
  - Structured logging, connection pooling, documentation, deployment prep

**Task Distribution**:
- **User story tasks**: 66 tasks mapped to specific stories
  - US1: 11 tasks (create task functionality)
  - US2: 10 tasks (list tasks with pagination)
  - US3: 9 tasks (single task retrieval)
  - US4: 12 tasks (update task)
  - US5: 10 tasks (delete task)
  - US6: 6 tasks (filter by status)
  - US7: 8 tasks (authentication enforcement)
- **Infrastructure tasks**: 34 tasks (setup, foundational, migrations, polish)
- **Test tasks**: ~35 tasks marked OPTIONAL (not required by spec)
- **Parallel tasks**: 15 tasks marked [P] for concurrent execution

**Dependencies & Execution Order**:

1. **Phase Dependencies**:
   - Setup (Phase 1) → Foundational (Phase 2) → User Stories (Phases 3-9)
   - Foundational BLOCKS all user stories (critical path)
   - After Foundational: all user stories can proceed in parallel or by priority
   - Database Migrations can start after Task model created (T019)

2. **MVP Path** (shortest path to working product):
   - Phase 1 (Setup) → Phase 2 (Foundational) → Phase 3 (US1) + Phase 4 (US2) + Phase 5 (US7) → Phase 10 (Migrations)
   - Total: 44 tasks for MVP (create + list + auth)

3. **Parallel Opportunities**:
   - Setup tasks T003-T005 can run in parallel
   - Foundational tasks T008-T010 can run in parallel
   - After Foundational: US1, US2, US7 can be worked on simultaneously by different developers
   - All test tasks within a story can run in parallel

**Implementation Strategies**:

1. **MVP First** (for solo developer or tight deadline):
   - Complete Setup + Foundational (15 tasks)
   - Complete US1 + US2 + US7 (29 tasks)
   - Complete Migrations (6 tasks)
   - Total: 50 tasks for secure, functional MVP

2. **Incremental Delivery** (for continuous deployment):
   - Setup + Foundational → Deploy foundation
   - Add US1 → Test independently → Deploy (can create tasks)
   - Add US2 → Test independently → Deploy (can list tasks)
   - Add US7 → Test independently → Deploy (secure MVP)
   - Continue adding US3-US6 incrementally

3. **Parallel Team** (3 developers):
   - All: Complete Setup + Foundational together
   - Dev A: US1 (Create) → US3 (Get) → US6 (Filter)
   - Dev B: US2 (List) → US4 (Update) → Migrations
   - Dev C: US7 (Auth) → US5 (Delete) → Contract Testing
   - Team: Merge and complete Polish together

**Constitution Compliance**: ✅ All tasks align with 8 core principles:
- Spec-driven: All tasks derived from spec.md requirements
- RESTful API: All endpoints follow REST conventions
- JWT Auth: Authentication tasks enforce JWT on all endpoints
- Multi-tenant: TaskService methods enforce user_id filtering
- Clean Architecture: Clear separation (API → Services → Models → DB)
- SQLModel-only: All database access via SQLModel ORM (no raw SQL)
- Structured Errors: Exception handlers map domain errors to HTTP responses
- Env Config: config.py uses Pydantic BaseSettings

**Ready for Implementation**: Tasks can be executed sequentially (solo) or in parallel (team) starting with Phase 1.

## Outcome

- ✅ Impact: Created comprehensive 100-task implementation breakdown organized by user story, enabling independent testing and parallel development. MVP path (44 tasks) clearly identified. All tasks map to functional requirements and follow constitutional principles.
- 🧪 Tests: N/A (planning phase - test tasks included as OPTIONAL best practice, ~35 test tasks available if needed)
- 📁 Files: Created tasks.md (650 lines) with 100 atomic tasks organized across 12 phases, dependency graph, 3 implementation strategies, and success validation checklist
- 🔁 Next prompts: Ready for implementation via `/sp.implement` or manual execution. Recommend MVP-first approach (Phases 1-5 + 10) to deliver secure task creation and retrieval. For team execution, begin with Setup + Foundational, then parallelize P1 stories.
- 🧠 Reflection: Task breakdown successfully balances atomic granularity with user story independence. Each story phase can be developed and tested separately, enabling true incremental delivery. Foundational phase (T006-T015) correctly identified as critical path blocking all features. Parallel opportunities clearly marked throughout. Test tasks appropriately flagged as OPTIONAL since spec does not explicitly require them. Task distribution (66 story tasks, 34 infrastructure) reflects clean architecture emphasis. Dependency graph enables both solo sequential execution and team parallel execution. Success validation checklist provides clear acceptance criteria alignment.

## Evaluation notes (flywheel)

- Failure modes observed: None - task generation completed successfully with full traceability to spec requirements
- Graders run and results (PASS/FAIL): Format validation PASSED (100 unique IDs, all have file paths); User story mapping PASSED (66 tasks across 7 stories); Constitution alignment PASSED (all 8 principles reflected in tasks); Dependency logic PASSED (foundational blocks stories, parallel marks correct)
- Prompt variant (if applicable): N/A (initial task generation)
- Next experiment (smallest change to try): Consider adding estimated effort (S/M/L) to each task for sprint planning; validate task breakdown against typical FastAPI/SQLModel project setup times; gather feedback on task granularity from implementation phase
