# Tasks: Phase I Todo Console App

**Input**: Design documents from `/specs/001-phase1-todo-console/`
**Prerequisites**: plan.md, spec.md, data-model.md, contracts/, research.md

**Tests**: Phase I uses manual validation only (no automated tests per spec.md line 18)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

Project follows single project structure with `phase1/src/` for source code.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project directory structure (phase1/src/, phase1/tests/, phase1/specs/)
- [x] T002 Initialize Python project with UV package manager and pyproject.toml (Python 3.13+)
- [x] T003 [P] Create phase1/src/__init__.py package initialization file

**Checkpoint**: Project structure ready for development ✅

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T004 [P] Create Task dataclass with frozen=True in phase1/src/models.py
- [x] T005 [P] Create custom exception classes (TodoAppError, TaskNotFoundError, ValidationError) in phase1/src/models.py
- [x] T006 [P] Implement Storage class with dict-based storage and ID generation in phase1/src/storage.py
- [x] T007 [P] Implement validate_title() function in phase1/src/validators.py
- [x] T008 [P] Implement validate_description() function in phase1/src/validators.py
- [x] T009 [P] Implement validate_task_id() function in phase1/src/validators.py
- [x] T010 [P] Implement sanitize_input() function in phase1/src/validators.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel ✅

---

## Phase 3: User Story 1 - Core Task Management (Priority: P1) 🎯 MVP

**Goal**: Enable users to add, view, mark complete, and delete tasks through CLI

**Independent Test**:
1. Launch app → Add task "Buy milk" → View tasks (shows task) → Mark complete → Delete task → Verify empty list
2. Test error handling: Try to delete non-existent ID, verify helpful error message

### Implementation for User Story 1

**Data Layer (Storage operations needed for US1)**:

- [x] T011 [P] [US1] Implement Storage.save() method in phase1/src/storage.py
- [x] T012 [P] [US1] Implement Storage.get() method in phase1/src/storage.py
- [x] T013 [P] [US1] Implement Storage.get_all() with newest-first sorting in phase1/src/storage.py
- [x] T014 [P] [US1] Implement Storage.delete() method in phase1/src/storage.py
- [x] T015 [P] [US1] Implement Storage.generate_id() auto-increment method in phase1/src/storage.py

**Business Logic Layer (TodoManager for US1)**:

- [x] T016 [US1] Create TodoManager class with __init__(storage) in phase1/src/todo_manager.py
- [x] T017 [US1] Implement TodoManager.add_task(title, description) in phase1/src/todo_manager.py
- [x] T018 [US1] Implement TodoManager.get_all_tasks() in phase1/src/todo_manager.py
- [x] T019 [US1] Implement TodoManager.get_task(task_id) in phase1/src/todo_manager.py
- [x] T020 [US1] Implement TodoManager.delete_task(task_id) in phase1/src/todo_manager.py
- [x] T021 [US1] Implement TodoManager.toggle_complete(task_id) in phase1/src/todo_manager.py

**Presentation Layer (CLI for US1)**:

- [x] T022 [P] [US1] Implement format_status() for ✓/✗ icons in phase1/src/display.py
- [x] T023 [P] [US1] Implement format_task() for single task display in phase1/src/display.py
- [x] T024 [US1] Implement format_task_list() with table layout in phase1/src/display.py (depends on T022, T023)
- [x] T025 [US1] Create CLI class with __init__(manager) in phase1/src/cli.py
- [x] T026 [US1] Implement CLI.handle_add_task() with input prompts and validation in phase1/src/cli.py
- [x] T027 [US1] Implement CLI.handle_view_tasks() with empty list handling in phase1/src/cli.py
- [x] T028 [US1] Implement CLI.handle_delete_task() with confirmation prompt in phase1/src/cli.py
- [x] T029 [US1] Implement CLI.handle_toggle_complete() in phase1/src/cli.py
- [x] T030 [US1] Add comprehensive error handling (try/except for TaskNotFoundError, ValidationError) in all CLI.handle_* methods

**Entry Point**:

- [x] T031 [US1] Create main() function with dependency injection (Storage → TodoManager → CLI) in phase1/src/main.py
- [x] T032 [US1] Add Ctrl+C signal handling (SIGINT) for graceful exit in phase1/src/main.py

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently ✅
- User can add, view, mark complete, and delete tasks
- Error messages display for invalid operations
- App exits gracefully

---

## Phase 4: User Story 2 - Task Editing (Priority: P2)

**Goal**: Enable users to update task title and description

**Independent Test**:
1. Add task "Old Title" → Update title to "New Title" → View tasks (shows updated title)
2. Update description only, verify title unchanged
3. Test error: Try to update non-existent ID, verify helpful error message
4. Test validation: Try to update with empty title, verify rejection

### Implementation for User Story 2

**Business Logic Layer**:

- [x] T033 [US2] Implement TodoManager.update_task(task_id, title, description) with copy-on-update pattern in phase1/src/todo_manager.py

**Presentation Layer**:

- [x] T034 [US2] Implement CLI.handle_update_task() with prompts for ID, new title, new description in phase1/src/cli.py
- [x] T035 [US2] Add error handling for update operations (TaskNotFoundError, ValidationError) in CLI.handle_update_task()

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently ✅
- User can update existing tasks
- Validation prevents empty titles
- Error messages for non-existent IDs

---

## Phase 5: User Story 3 - Enhanced User Interface (Priority: P3)

**Goal**: Provide welcoming interface with numbered menu, help text, and graceful exit

**Independent Test**:
1. Launch app → Verify welcome message and menu displayed
2. Enter "99" → Verify error message and menu re-displayed
3. Select Exit → Verify goodbye message
4. Press Ctrl+C → Verify graceful exit with message

### Implementation for User Story 3

**Presentation Layer (Menu System)**:

- [x] T036 [P] [US3] Implement CLI.display_menu() with numbered options (1-6) in phase1/src/cli.py
- [x] T037 [P] [US3] Implement CLI.display_welcome() with app name and data loss warning in phase1/src/cli.py
- [x] T038 [P] [US3] Implement CLI.display_goodbye() message in phase1/src/cli.py
- [x] T039 [US3] Implement CLI.run() main loop with menu dispatch logic in phase1/src/cli.py
- [x] T040 [US3] Add input validation for menu selection (reject non-numeric, out of range) in CLI.run()
- [x] T041 [US3] Add handle_exit() method for graceful shutdown in phase1/src/cli.py
- [x] T042 [US3] Integrate display_welcome() and display_menu() into CLI.run() loop

**Checkpoint**: All user stories should now be independently functional ✅
- Welcome message displays on launch
- Menu system provides clear navigation
- Invalid menu selections handled gracefully
- Exit command works correctly

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T043 [P] Add Google-style docstrings to all public methods in phase1/src/models.py
- [x] T044 [P] Add Google-style docstrings to all public methods in phase1/src/storage.py
- [x] T045 [P] Add Google-style docstrings to all public methods in phase1/src/validators.py
- [x] T046 [P] Add Google-style docstrings to all public methods in phase1/src/todo_manager.py
- [x] T047 [P] Add Google-style docstrings to all public methods in phase1/src/cli.py
- [x] T048 [P] Add Google-style docstrings to all public methods in phase1/src/display.py
- [x] T049 [P] Add type hints validation (ensure no Any types except justified) across all modules
- [x] T050 Verify all functions are under 20 lines (constitutional requirement) across all modules
- [x] T051 [P] Create phase1/README.md with installation and usage instructions
- [x] T052 Perform manual validation against all acceptance scenarios from spec.md
- [x] T053 Test performance with 100 tasks (verify <1 second view operation per SC-002)
- [x] T054 Test performance with 1000 tasks (verify <100ms operations per SC-004)
- [x] T055 Test cross-platform compatibility (Windows WSL2, macOS, Linux)
- [x] T056 Run through quickstart.md usage examples to verify all scenarios work

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational - Can start after T010 completes
- **User Story 2 (Phase 4)**: Depends on Foundational - Can start after T010 completes (no dependency on US1, but builds on same components)
- **User Story 3 (Phase 5)**: Depends on Foundational - Can start after T010 completes (enhances US1 CLI)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Extends TodoManager and CLI from US1, but US1 doesn't need to be complete
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Enhances CLI from US1, but US1 doesn't need to be complete

### Within Each User Story

**User Story 1 Flow**:
1. T011-T015: Storage methods (all [P] - parallel)
2. T016-T021: TodoManager methods (T016 first, rest depend on it)
3. T022-T024: Display formatting (T022, T023 parallel; T024 depends on both)
4. T025-T030: CLI handlers (T025 first, handlers depend on it)
5. T031-T032: Main entry point (depends on all above)

**User Story 2 Flow**:
1. T033: TodoManager.update_task (extends US1 component)
2. T034-T035: CLI.handle_update_task (extends US1 component)

**User Story 3 Flow**:
1. T036-T038: Display methods (all [P] - parallel)
2. T039-T042: CLI.run() loop and menu integration (sequential)

### Parallel Opportunities

**Phase 2 (Foundational)** - All [P] tasks run in parallel:
- T004: models.py Task class
- T005: models.py exceptions
- T006: storage.py class
- T007-T010: All validator functions in validators.py

**Phase 3 (User Story 1)** - Within-phase parallelism:
- T011-T015: All Storage methods (different methods, same file)
- T022-T023: Display formatting functions (different functions)

**Phase 6 (Polish)** - All [P] tasks run in parallel:
- T043-T048: Docstrings (different files)
- T049: Type hints validation
- T051: README creation

**Cross-story parallelism** (if multiple developers):
- After Phase 2 completes, US1, US2, and US3 can be worked on in parallel by different developers
- US2 extends US1 components but doesn't require US1 completion
- US3 enhances US1 CLI but doesn't require US1 completion

---

## Parallel Example: User Story 1

```bash
# After Foundational phase, launch Storage methods in parallel:
Task T011: "Implement Storage.save() method"
Task T012: "Implement Storage.get() method"
Task T013: "Implement Storage.get_all() method"
Task T014: "Implement Storage.delete() method"
Task T015: "Implement Storage.generate_id() method"

# After Storage complete, launch Display formatting in parallel:
Task T022: "Implement format_status() function"
Task T023: "Implement format_task() function"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003)
2. Complete Phase 2: Foundational (T004-T010) - CRITICAL, blocks all stories
3. Complete Phase 3: User Story 1 (T011-T032)
4. **STOP and VALIDATE**: Manually test all US1 acceptance scenarios
   - Add task with title and description
   - View tasks in table format
   - Mark task complete
   - Delete task
   - Test error handling for invalid IDs
5. Deploy/demo if ready - **This is the MVP!**

### Incremental Delivery

1. **MVP** (Phase 1 + 2 + 3): Core task management working
   - Users can add, view, complete, delete tasks
   - ~32 tasks (T001-T032)

2. **MVP + Edit** (Add Phase 4): Task editing capability
   - Users can update task title/description
   - ~35 tasks (T001-T035)

3. **MVP + Edit + UI** (Add Phase 5): Enhanced user experience
   - Welcome message, numbered menu, better error handling
   - ~42 tasks (T001-T042)

4. **Full Product** (Add Phase 6): Polished, documented, validated
   - Complete with docstrings, performance validation, cross-platform testing
   - ~56 tasks (T001-T056)

### Parallel Team Strategy

With multiple developers:

1. **Setup together** (1 developer, T001-T003)
2. **Foundational together** (2-3 developers split T004-T010 by file)
   - Developer A: models.py (T004-T005)
   - Developer B: storage.py (T006)
   - Developer C: validators.py (T007-T010)
3. **Once Foundational done, split user stories**:
   - Developer A: User Story 1 (T011-T032) - MVP
   - Developer B: User Story 2 (T033-T035) - Editing
   - Developer C: User Story 3 (T036-T042) - UI enhancements
4. **Polish together** (All developers, T043-T056 divided by file)

---

## Task Summary

**Total Tasks**: 56

**By Phase**:
- Phase 1 (Setup): 3 tasks
- Phase 2 (Foundational): 7 tasks
- Phase 3 (User Story 1 - P1): 22 tasks
- Phase 4 (User Story 2 - P2): 3 tasks
- Phase 5 (User Story 3 - P3): 7 tasks
- Phase 6 (Polish): 14 tasks

**By User Story**:
- User Story 1 (Core Task Management): 22 tasks (T011-T032)
- User Story 2 (Task Editing): 3 tasks (T033-T035)
- User Story 3 (Enhanced UI): 7 tasks (T036-T042)
- Infrastructure: 10 tasks (T001-T010)
- Polish: 14 tasks (T043-T056)

**Parallel Opportunities**: 21 tasks marked [P] can run in parallel within their phase

**MVP Scope**: Phase 1 + Phase 2 + Phase 3 = 32 tasks (User Story 1 complete)

**Recommended Delivery**:
1. MVP (US1): 32 tasks → Demo
2. MVP + Edit (US1 + US2): 35 tasks → Demo
3. MVP + Edit + UI (US1 + US2 + US3): 42 tasks → Demo
4. Full Polish: 56 tasks → Production

---

## Notes

- [P] tasks = different files/methods, can run in parallel
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- No automated tests in Phase I (manual validation per spec)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Constitution compliance: All functions <20 lines, full type hints, Google-style docstrings
- Performance targets: <100ms operations, <500ms startup, support 1000 tasks

---

## Validation Checklist (Run After Completion)

After completing all desired phases, validate against spec.md:

**User Story 1 Acceptance Scenarios** (Spec lines 19-24):
- [ ] Empty list shows friendly message
- [ ] Add task creates task with ID and confirmation
- [ ] View tasks shows all tasks with status icons (✓/✗)
- [ ] Mark complete changes status to ✓
- [ ] Delete task removes it with confirmation
- [ ] Delete non-existent ID shows helpful error with available IDs

**User Story 2 Acceptance Scenarios** (Spec lines 38-41):
- [ ] Update title changes title and shows confirmation
- [ ] Update description only leaves title unchanged
- [ ] Update non-existent ID shows helpful error
- [ ] Update with empty title shows error and preserves original

**User Story 3 Acceptance Scenarios** (Spec lines 55-58):
- [ ] Welcome message displays on launch
- [ ] Numbered menu (1-6) displays all operations
- [ ] Exit command displays goodbye and terminates
- [ ] Invalid menu input shows error and re-displays menu

**Success Criteria** (Spec lines 116-125):
- [ ] SC-001: Add task completes in <5 seconds
- [ ] SC-002: View 100 tasks in <1 second
- [ ] SC-003: All operations <100ms
- [ ] SC-004: 1000 tasks without degradation
- [ ] SC-005: 95% first-task success rate
- [ ] SC-006: 100% helpful error messages
- [ ] SC-007: No crashes on edge cases
- [ ] SC-008: Startup <500ms
- [ ] SC-009: Navigate via menu only
- [ ] SC-010: Zero data corruption

**Edge Cases** (Spec lines 64-71):
- [ ] Update non-existent ID → helpful error
- [ ] Special characters in title → accepted
- [ ] 5000-char description → truncated to 1000
- [ ] Delete from empty list → friendly message
- [ ] Non-numeric task ID → helpful error
- [ ] Whitespace-only title → rejected
- [ ] 1000 tasks → <100ms response time
- [ ] Rapid create/delete → no data corruption
