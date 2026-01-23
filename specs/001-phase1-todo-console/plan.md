# Implementation Plan: Phase I Todo Console App

**Branch**: `001-phase1-todo-console` | **Date**: 2026-01-02 | **Spec**: [spec.md](../../../phase1/specs/001-todo-console-app/spec.md)
**Input**: Feature specification from `/phase1/specs/001-todo-console-app/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a command-line todo management application with in-memory storage, supporting CRUD operations (create, read, update, delete) for tasks. The application features a numbered menu interface, task status tracking (complete/incomplete), and strict layered architecture (Presentation, Business Logic, Data). All operations must complete in under 100ms, support up to 1000 tasks, and work identically across Windows WSL2, macOS, and Linux platforms.

**Technical Approach**: Three-layer architecture using Python 3.13+ with strict type safety, dataclasses for immutable data models, and in-memory dictionary-based storage for O(1) task lookups.

## Technical Context

**Language/Version**: Python 3.13+
**Primary Dependencies**: Standard library only (dataclasses, datetime, typing)
**Storage**: In-memory dictionary mapping task IDs to Task objects
**Testing**: pytest (Phase II+), manual validation for Phase I
**Target Platform**: Cross-platform CLI (Windows WSL2, macOS, Linux)
**Project Type**: Single project (CLI application)
**Performance Goals**: All operations < 100ms, startup < 500ms, search < 50ms @ 1000 tasks
**Constraints**: No third-party libraries for core functionality, no persistent storage, maximum 20 lines per function
**Scale/Scope**: Support 1000 tasks in memory, < 50MB memory footprint

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### ✅ I. Separation of Concerns (NON-NEGOTIABLE)
- **Status**: PASS
- **Verification**: Architecture explicitly defines three layers:
  - UI Layer (`src/cli.py`, `src/display.py`, `src/main.py`)
  - Business Logic Layer (`src/todo_manager.py`, `src/validators.py`)
  - Data Layer (`src/models.py`, `src/storage.py`)
- **Enforcement**: No business logic in CLI, no direct data access from UI, no I/O in business logic

### ✅ II. Type Safety (NON-NEGOTIABLE)
- **Status**: PASS
- **Verification**: All components designed with full type annotations
- **Enforcement**: Python 3.13+ type hints, no `Any` types, explicit return types for all functions

### ✅ III. Single Responsibility Principle
- **Status**: PASS
- **Verification**: Each component has one clear responsibility
  - TodoManager: Task operations only
  - Storage: CRUD and ID generation only
  - Validators: Input validation only
  - Display: Formatting only
  - CLI: User interaction routing only
- **Enforcement**: Functions decomposed to stay under 20-line limit

### ✅ IV. Immutability by Default
- **Status**: PASS with justified exception
- **Verification**: Task model uses `@dataclass(frozen=True)`
- **Exception**: Storage requires mutable dict for CRUD operations (performance requirement)
- **Justification**: In-memory CRUD requires mutation; frozen Task models prevent accidental modification

### ✅ V. Input Validation and Error Handling (NON-NEGOTIABLE)
- **Status**: PASS
- **Verification**:
  - Validators component handles all input validation
  - Custom exceptions (TaskNotFoundError, ValidationError) for clear error handling
  - CLI catches all exceptions and displays user-friendly messages
- **Enforcement**: No stack traces to users, explicit error messages with guidance

### ✅ VI. Self-Documenting Code
- **Status**: PASS
- **Verification**: Interface contracts show descriptive names (add_task, get_all_tasks, etc.)
- **Enforcement**: Google-style docstrings required, clear method names, minimal comments

### ✅ VII. Test-Driven Boundaries
- **Status**: PASS
- **Verification**:
  - No global state (Storage instance injected into TodoManager)
  - Pure functions in validators
  - Testable design with clear interfaces
- **Enforcement**: Injectable dependencies, state parameterization

### Technology Constraints Check

#### ✅ Language and Runtime
- **Python 3.13+**: PASS - specified in requirements
- **Standard Library Only**: PASS - no external dependencies except dev tools
- **Platform Support**: PASS - cross-platform compatibility required

#### ✅ Storage and State
- **In-Memory Only**: PASS - explicit requirement, data lost on exit
- **Data Structures**: PASS - dict, list, dataclass used
- **Single Source of Truth**: PASS - one Storage instance

#### ✅ Development Workflow
- **Claude Code Exclusive**: PASS - aligned with project development model
- **Specification-Driven**: PASS - this plan follows spec.md

### ✅ Performance Requirements
- **All operations < 100ms**: PASS - dict lookups are O(1), list operations are O(n) for n≤1000
- **Startup < 500ms**: PASS - no I/O, minimal initialization
- **Search < 50ms**: PASS - dict.values() iteration for 1000 items well under 50ms

### ✅ User Experience Principles
- **Clear error messages**: PASS - validation errors include guidance
- **Immediate confirmation**: PASS - CLI displays success/failure after each operation
- **Graceful exit**: PASS - exit command and Ctrl+C handling specified

**GATE STATUS**: ✅ PASSED - All constitution principles satisfied. Proceed to Phase 0.

## Project Structure

### Documentation (this feature)

```text
specs/001-phase1-todo-console/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
│   ├── TodoManager.py   # Interface contract for TodoManager
│   ├── Storage.py       # Interface contract for Storage
│   └── Validators.py    # Interface contract for Validators
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
phase1/
├── src/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # Entry point and menu loop (Layer 1: Presentation)
│   ├── cli.py               # User input/output handling (Layer 1: Presentation)
│   ├── display.py           # Formatting and visual presentation (Layer 1: Presentation)
│   ├── todo_manager.py      # Core task operations (Layer 2: Business Logic)
│   ├── validators.py        # Input validation logic (Layer 2: Business Logic)
│   ├── models.py            # Task data model - dataclass (Layer 3: Data)
│   └── storage.py           # In-memory storage management (Layer 3: Data)
├── tests/
│   ├── __init__.py
│   └── .gitkeep             # Placeholder for future tests
├── pyproject.toml           # UV project configuration
├── README.md                # User-facing documentation
├── CLAUDE.md                # Claude Code development rules
└── specs/                   # Feature specifications
    └── 001-todo-console-app/
        └── spec.md
```

**Structure Decision**: Selected "Option 1: Single project" because this is a standalone CLI application with no web/mobile components. The three-layer architecture (Presentation, Business Logic, Data) maps cleanly to the `src/` directory with clear module boundaries.

## Complexity Tracking

*No violations - all constitution principles satisfied without exceptions.*

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Storage mutability | In-memory CRUD requires mutable dict | Immutable dict would require full copy on each operation (O(n) vs O(1)) |

## Architecture

### System Architecture: 3-Layer Design

```text
┌─────────────────────────────────────────────────┐
│         Layer 1: Presentation (CLI)             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │ main.py  │  │  cli.py  │  │display.py│      │
│  │ (Entry)  │  │ (Input)  │  │ (Output) │      │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘      │
└───────┼─────────────┼─────────────┼────────────┘
        │             │             │
        ▼             ▼             ▼
┌─────────────────────────────────────────────────┐
│      Layer 2: Business Logic                    │
│  ┌──────────────────┐  ┌─────────────────┐     │
│  │ todo_manager.py  │  │ validators.py   │     │
│  │ (CRUD ops)       │  │ (Validation)    │     │
│  └────────┬─────────┘  └─────────────────┘     │
└───────────┼──────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────┐
│         Layer 3: Data Layer                     │
│  ┌──────────┐  ┌──────────┐                    │
│  │models.py │  │storage.py│                    │
│  │ (Task)   │  │ (Store)  │                    │
│  └──────────┘  └──────────┘                    │
└─────────────────────────────────────────────────┘
```

### Component Design

#### Component: Task (Data Model)

**Location**: `src/models.py`
**Type**: Immutable data class
**Dependencies**: None

**Attributes**:
```python
@dataclass(frozen=True)
class Task:
    id: int
    title: str
    description: str
    completed: bool
    created_at: datetime
```

**Methods**:
- `to_dict() -> dict[str, Any]`: Serialize task to dictionary
- `__str__() -> str`: Human-readable string representation

**Design Rationale**: Frozen dataclass ensures immutability, preventing accidental modification. Explicit types provide self-documentation. No business logic - pure data container.

---

#### Component: Storage

**Location**: `src/storage.py`
**Type**: Service class
**Dependencies**: Task (models.py)

**State**:
```python
class Storage:
    _tasks: dict[int, Task]  # Private, ID → Task mapping
    _next_id: int             # Auto-increment counter
```

**Interface**:
```python
def save(task: Task) -> None
def get(task_id: int) -> Task | None
def get_all() -> list[Task]
def delete(task_id: int) -> bool
def generate_id() -> int
```

**Design Rationale**:
- Dict provides O(1) lookups by ID (meets <100ms requirement)
- List return from `get_all()` enables sorting by creation time
- `generate_id()` centralizes ID assignment logic
- Private `_tasks` prevents direct external modification

---

#### Component: TodoManager

**Location**: `src/todo_manager.py`
**Type**: Service class
**Dependencies**: Storage, Task, Validators

**State**:
```python
class TodoManager:
    _storage: Storage  # Injected dependency
```

**Interface**:
```python
def add_task(title: str, description: str = "") -> Task
def get_all_tasks() -> list[Task]
def get_task(task_id: int) -> Task
def update_task(task_id: int, title: str | None = None,
                description: str | None = None) -> Task
def delete_task(task_id: int) -> bool
def toggle_complete(task_id: int) -> Task
```

**Design Rationale**:
- Single responsibility: orchestrate task operations
- No direct storage access from outside (encapsulation)
- Raises `TaskNotFoundError` and `ValidationError` for error handling
- Optional parameters in `update_task` allow partial updates

**Error Handling**:
- Validates via `Validators` before operations
- Raises custom exceptions (never generic exceptions)
- No business logic in exception handling (delegated to CLI)

---

#### Component: Validators

**Location**: `src/validators.py`
**Type**: Pure functions module
**Dependencies**: None

**Interface**:
```python
def validate_title(title: str) -> str
def validate_description(description: str) -> str
def validate_task_id(task_id: Any) -> int
def sanitize_input(text: str) -> str
```

**Design Rationale**:
- Pure functions (no side effects) enable easy testing
- Returns sanitized value or raises `ValidationError`
- Centralized validation prevents duplication across components

**Validation Rules**:
- **Title**: 1-200 characters, non-empty, not whitespace-only
- **Description**: Max 1000 characters, truncate with warning if exceeded
- **Task ID**: Must be positive integer, parseable from string

---

#### Component: CLI

**Location**: `src/cli.py`
**Type**: Controller class
**Dependencies**: TodoManager, Display

**State**:
```python
class CLI:
    _manager: TodoManager  # Injected dependency
```

**Interface**:
```python
def run() -> None
def display_menu() -> None
def handle_add_task() -> None
def handle_view_tasks() -> None
def handle_update_task() -> None
def handle_delete_task() -> None
def handle_toggle_complete() -> None
```

**Design Rationale**:
- Each `handle_*` method corresponds to one menu option
- Catches all exceptions from TodoManager and displays user-friendly messages
- No business logic - only I/O and routing
- Delegates formatting to Display component

---

#### Component: Display

**Location**: `src/display.py`
**Type**: Pure functions module
**Dependencies**: Task (models.py)

**Interface**:
```python
def format_task_list(tasks: list[Task]) -> str
def format_task(task: Task) -> str
def format_status(completed: bool) -> str
def create_table(headers: list[str], rows: list[list[str]]) -> str
```

**Design Rationale**:
- Pure functions for testability
- Single responsibility: formatting only
- Returns formatted strings (no printing)
- CLI component handles actual output

**Formatting Conventions**:
- Status icons: ✓ (complete) / ✗ (incomplete)
- Table layout for task lists
- Reverse chronological order (newest first)

---

#### Component: Main Entry Point

**Location**: `src/main.py`
**Type**: Entry point script
**Dependencies**: CLI, TodoManager, Storage

**Responsibilities**:
- Initialize Storage instance
- Inject Storage into TodoManager
- Inject TodoManager into CLI
- Start CLI event loop
- Handle Ctrl+C gracefully

**Flow**:
```python
def main() -> None:
    storage = Storage()
    manager = TodoManager(storage)
    cli = CLI(manager)
    cli.run()

if __name__ == "__main__":
    main()
```

**Design Rationale**: Dependency injection at startup, clean separation of concerns, single point of initialization.

---

### Data Flow Diagrams

#### Flow 1: Add Task

```text
User Input "Add Task"
  │
  ▼
CLI.handle_add_task()
  │ (prompts for title, description)
  ▼
Validators.validate_title() → returns sanitized title or raises ValidationError
Validators.validate_description() → returns sanitized description
  │
  ▼
TodoManager.add_task(title, description)
  │ (creates Task with generated ID and current timestamp)
  ▼
Storage.save(task)
  │ (stores in _tasks dict)
  ▼
Response: Task object
  │
  ▼
CLI displays confirmation
  │
  ▼
User sees: "✓ Task added successfully: [ID] Title"
```

#### Flow 2: View Tasks

```text
User Input "View Tasks"
  │
  ▼
CLI.handle_view_tasks()
  │
  ▼
TodoManager.get_all_tasks()
  │
  ▼
Storage.get_all() → returns list[Task]
  │ (sorted by created_at desc)
  ▼
Display.format_task_list(tasks)
  │ (creates table with ID, Status, Title, Description)
  ▼
CLI prints formatted output
  │
  ▼
User sees table:
┌────┬────────┬─────────────┬─────────────┐
│ ID │ Status │ Title       │ Description │
├────┼────────┼─────────────┼─────────────┤
│ 3  │   ✗    │ Buy milk    │ At store    │
│ 2  │   ✓    │ Finish work │ Submit PR   │
│ 1  │   ✗    │ Call mom    │             │
└────┴────────┴─────────────┴─────────────┘
```

#### Flow 3: Update Task

```text
User Input "Update Task"
  │
  ▼
CLI.handle_update_task()
  │ (prompts for task ID, new title, new description)
  ▼
Validators.validate_task_id(input) → returns int or raises ValidationError
Validators.validate_title(new_title) → if provided
Validators.validate_description(new_desc) → if provided
  │
  ▼
TodoManager.update_task(id, title, description)
  │
  ▼
Storage.get(task_id) → Task or None
  │ (if None, raise TaskNotFoundError)
  ▼
Create new Task with updated fields (immutability)
  │
  ▼
Storage.save(updated_task)
  │ (replaces old task in dict)
  ▼
Response: Updated Task object
  │
  ▼
CLI displays confirmation
  │
  ▼
User sees: "✓ Task #[ID] updated successfully"
```

#### Flow 4: Delete Task

```text
User Input "Delete Task"
  │
  ▼
CLI.handle_delete_task()
  │ (prompts for task ID)
  ▼
Validators.validate_task_id(input) → returns int or raises ValidationError
  │
  ▼
CLI prompts: "Delete task #[ID]? (y/n)"
  │
  ▼ (if yes)
TodoManager.delete_task(task_id)
  │
  ▼
Storage.get(task_id) → verify exists (raise TaskNotFoundError if not)
Storage.delete(task_id) → removes from dict, returns True
  │
  ▼
CLI displays confirmation
  │
  ▼
User sees: "✓ Task #[ID] deleted successfully"
```

#### Flow 5: Toggle Complete Status

```text
User Input "Mark Complete/Incomplete"
  │
  ▼
CLI.handle_toggle_complete()
  │ (prompts for task ID)
  ▼
Validators.validate_task_id(input) → returns int or raises ValidationError
  │
  ▼
TodoManager.toggle_complete(task_id)
  │
  ▼
Storage.get(task_id) → get current task (raise TaskNotFoundError if not found)
  │
  ▼
Create new Task with inverted completed status (immutability)
  │
  ▼
Storage.save(updated_task)
  │
  ▼
Response: Updated Task object
  │
  ▼
CLI displays confirmation
  │
  ▼
User sees: "✓ Task #[ID] marked as complete" (or "incomplete")
```

---

### Error Handling Strategy

#### Custom Exceptions

**Location**: `src/models.py` (alongside Task)

```python
class TodoAppError(Exception):
    """Base exception for all todo app errors."""
    pass

class TaskNotFoundError(TodoAppError):
    """Raised when a task ID does not exist."""
    def __init__(self, task_id: int, available_ids: list[int]):
        self.task_id = task_id
        self.available_ids = available_ids
        super().__init__(f"Task ID {task_id} not found")

class ValidationError(TodoAppError):
    """Raised when user input fails validation."""
    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")
```

#### Exception Handling Flow

```text
┌─────────────────────────────────────────┐
│  CLI Layer (User-Facing)                │
│  - Catches ALL exceptions               │
│  - Displays friendly messages           │
│  - Never shows stack traces             │
│  - Returns to main menu                 │
└─────────────────────────────────────────┘
                  ▲
                  │ Raises exceptions
                  │
┌─────────────────────────────────────────┐
│  Business Logic Layer                   │
│  - Raises TaskNotFoundError             │
│  - Raises ValidationError               │
│  - No exception handling (propagates up)│
└─────────────────────────────────────────┘
                  ▲
                  │ Raises exceptions
                  │
┌─────────────────────────────────────────┐
│  Data Layer                             │
│  - Returns None for missing items       │
│  - No exceptions raised here            │
└─────────────────────────────────────────┘
```

#### Error Messages

**Good Error Message Examples**:
```text
Error: Task ID 99 not found.
Available task IDs: 1, 2, 3, 5, 8
Use 'View Tasks' to see all tasks.

Error: Title cannot be empty or whitespace-only.
Please provide a valid title (1-200 characters).

Error: Invalid task ID. Please enter a number.
```

**Implementation in CLI**:
```python
try:
    manager.delete_task(task_id)
except TaskNotFoundError as e:
    print(f"Error: Task ID {e.task_id} not found.")
    print(f"Available task IDs: {', '.join(map(str, e.available_ids))}")
    print("Use 'View Tasks' to see all tasks.")
except ValidationError as e:
    print(f"Error: {e.message}")
    print("Please try again with valid input.")
```

---

### State Management

#### Single Storage Instance

**Creation**: Instantiated in `main.py` at application startup
**Lifetime**: Exists for duration of program execution
**Scope**: Injected into TodoManager, never directly accessed by CLI

**State Diagram**:
```text
┌─────────────────────────────────────────┐
│  Application Startup                    │
│  Storage() → Empty dict, next_id = 1    │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  User adds Task #1                      │
│  _tasks = {1: Task(id=1, ...)}          │
│  _next_id = 2                           │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  User adds Task #2                      │
│  _tasks = {1: Task(...), 2: Task(...)}  │
│  _next_id = 3                           │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  User deletes Task #1                   │
│  _tasks = {2: Task(...)}                │
│  _next_id = 3 (never decrements)        │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  Application Exit (Ctrl+C or Exit menu) │
│  All data lost (in-memory only)         │
└─────────────────────────────────────────┘
```

**Key Invariants**:
1. `_next_id` is monotonically increasing (never reused)
2. Task IDs are unique across the session
3. Deleted task IDs are never reused
4. All tasks in `_tasks` have unique IDs matching their dict key

---

## Interface Contracts

### TodoManager Interface

```python
class TodoManager:
    """Orchestrates task operations with validation and error handling."""

    def __init__(self, storage: Storage) -> None:
        """Initialize TodoManager with storage dependency.

        Args:
            storage: Storage instance for task persistence
        """
        ...

    def add_task(self, title: str, description: str = "") -> Task:
        """Create a new task with validated inputs.

        Args:
            title: Task title (1-200 characters, required)
            description: Task description (max 1000 characters, optional)

        Returns:
            Created Task object with assigned ID

        Raises:
            ValidationError: If title or description fail validation
        """
        ...

    def get_all_tasks(self) -> list[Task]:
        """Retrieve all tasks sorted by creation time (newest first).

        Returns:
            List of all tasks, empty list if no tasks exist
        """
        ...

    def get_task(self, task_id: int) -> Task:
        """Retrieve a single task by ID.

        Args:
            task_id: Unique task identifier

        Returns:
            Task object with matching ID

        Raises:
            TaskNotFoundError: If task_id does not exist
        """
        ...

    def update_task(
        self,
        task_id: int,
        title: str | None = None,
        description: str | None = None
    ) -> Task:
        """Update task title and/or description.

        Args:
            task_id: Unique task identifier
            title: New title (if provided), must pass validation
            description: New description (if provided), must pass validation

        Returns:
            Updated Task object

        Raises:
            TaskNotFoundError: If task_id does not exist
            ValidationError: If title or description fail validation

        Note:
            At least one of title or description must be provided.
            Omitted fields retain their original values.
        """
        ...

    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID.

        Args:
            task_id: Unique task identifier

        Returns:
            True if task was deleted successfully

        Raises:
            TaskNotFoundError: If task_id does not exist
        """
        ...

    def toggle_complete(self, task_id: int) -> Task:
        """Toggle task completion status (complete ↔ incomplete).

        Args:
            task_id: Unique task identifier

        Returns:
            Updated Task object with inverted completion status

        Raises:
            TaskNotFoundError: If task_id does not exist
        """
        ...
```

---

### Storage Interface

```python
class Storage:
    """In-memory storage for tasks using dict for O(1) lookups."""

    def __init__(self) -> None:
        """Initialize empty storage with starting ID counter."""
        ...

    def save(self, task: Task) -> None:
        """Save or update a task in storage.

        Args:
            task: Task object to save (uses task.id as key)

        Note:
            If task.id already exists, replaces the existing task.
            Otherwise, adds new task to storage.
        """
        ...

    def get(self, task_id: int) -> Task | None:
        """Retrieve a task by ID.

        Args:
            task_id: Unique task identifier

        Returns:
            Task object if found, None otherwise
        """
        ...

    def get_all(self) -> list[Task]:
        """Retrieve all tasks.

        Returns:
            List of all tasks, empty list if no tasks exist

        Note:
            Returned list is sorted by created_at (newest first).
        """
        ...

    def delete(self, task_id: int) -> bool:
        """Delete a task by ID.

        Args:
            task_id: Unique task identifier

        Returns:
            True if task existed and was deleted, False if task not found
        """
        ...

    def generate_id(self) -> int:
        """Generate next unique task ID.

        Returns:
            Next auto-incrementing integer ID

        Note:
            IDs are never reused, even after deletion.
            Thread-safe for single-threaded application.
        """
        ...
```

---

### Validators Interface

```python
def validate_title(title: str) -> str:
    """Validate and sanitize task title.

    Args:
        title: User-provided title string

    Returns:
        Sanitized title (trimmed, validated)

    Raises:
        ValidationError: If title is empty, whitespace-only, or exceeds 200 characters
    """
    ...

def validate_description(description: str) -> str:
    """Validate and sanitize task description.

    Args:
        description: User-provided description string

    Returns:
        Sanitized description (trimmed, truncated to 1000 chars if needed)

    Note:
        Prints warning if description is truncated.
    """
    ...

def validate_task_id(task_id: Any) -> int:
    """Validate task ID input.

    Args:
        task_id: User input (string, int, or other type)

    Returns:
        Validated integer task ID

    Raises:
        ValidationError: If input cannot be parsed as positive integer
    """
    ...

def sanitize_input(text: str) -> str:
    """Sanitize user input by trimming whitespace.

    Args:
        text: Raw user input

    Returns:
        Trimmed string with leading/trailing whitespace removed
    """
    ...
```

---

## Non-Functional Requirements (NFRs)

### Performance Budget

| Operation | Target | Measurement | Mitigation if Exceeded |
|-----------|--------|-------------|------------------------|
| Add Task | < 100ms | Dict insert O(1) | Already optimal |
| View All Tasks | < 100ms | Dict.values() + sort O(n log n) | Pre-sort on insert if n > 100 |
| Get Task by ID | < 50ms | Dict lookup O(1) | Already optimal |
| Update Task | < 100ms | Dict lookup + replace O(1) | Already optimal |
| Delete Task | < 100ms | Dict delete O(1) | Already optimal |
| Toggle Complete | < 100ms | Dict lookup + replace O(1) | Already optimal |
| Startup Time | < 500ms | Import + init | Lazy imports if needed |

**Capacity Target**: 1000 tasks without degradation
**Memory Budget**: < 50MB for 100 tasks (< 500KB per task on average)

### Reliability

**SLO**: 100% uptime during session (no crashes)
**Error Budget**: 0 crashes per session
**Degradation Strategy**: Gracefully handle all input errors, never exit unexpectedly

**Error Handling Guarantees**:
- Invalid inputs do not crash app (ValidationError caught)
- Missing task IDs return helpful error (TaskNotFoundError with available IDs)
- Unexpected exceptions logged and displayed as generic error

### Security

**Input Validation**:
- No `eval()` or `exec()` - use safe parsing only
- Title/description limited to prevent memory exhaustion
- Task ID validated as integer to prevent injection

**Data Handling**:
- No sensitive data stored (no passwords, tokens)
- No external I/O (no file writes, network calls)
- No user authentication (single-user local app)

### Cross-Platform Compatibility

**Platforms Supported**:
- Windows WSL2 (Ubuntu 20.04+)
- macOS 12+ (Monterey and later)
- Linux (Ubuntu 20.04+, Fedora 35+)

**Testing Matrix**:
| Platform | Python Version | Status |
|----------|----------------|--------|
| WSL2 Ubuntu 22.04 | 3.13 | Required |
| macOS 14 Sonoma | 3.13 | Required |
| Ubuntu 22.04 LTS | 3.13 | Required |

**Platform-Specific Considerations**:
- UTF-8 encoding explicitly set for cross-platform compatibility
- No platform-specific terminal commands (no ANSI colors in Phase I)
- Path handling uses `pathlib` (not used in Phase I, but for future file I/O)

---

## Risk Analysis and Mitigation

### Top 3 Technical Risks

#### Risk 1: Data Loss on Crash
**Blast Radius**: All tasks lost if application crashes unexpectedly
**Probability**: Low (robust error handling per constitution)
**Mitigation**:
- Catch all exceptions in CLI layer (no unhandled exceptions)
- Display warning on startup: "Tasks are stored in memory and lost on exit"
- Graceful Ctrl+C handling (signal.signal for SIGINT)

**Kill Switch**: N/A (acceptable risk for Phase I per spec)

#### Risk 2: Performance Degradation at Scale
**Blast Radius**: Operations exceed 100ms at 1000+ tasks
**Probability**: Low (dict operations are O(1), sort is O(n log n))
**Mitigation**:
- Use dict for O(1) lookups by ID
- Pre-sort task list on retrieval (1000 * log(1000) ≈ 10,000 ops << 100ms)
- Benchmark at 1000 tasks during validation

**Guardrails**:
- Warn user if task count exceeds 500 (optional feature)
- Profile `get_all_tasks()` if performance issues reported

#### Risk 3: Terminal Incompatibility
**Blast Radius**: Formatting broken on some terminals, app unusable
**Probability**: Medium (wide variety of terminal emulators)
**Mitigation**:
- Use basic ASCII characters only (no Unicode beyond ✓/✗)
- Test on Windows Terminal, iTerm2, GNOME Terminal
- Fallback to plain text if formatting issues arise

**Guardrails**:
- Provide `--plain` flag (future) to disable all formatting
- Documented minimum terminal requirements in README

---

## Evaluation and Validation

### Definition of Done

**Code Quality**:
- [ ] All functions have type hints (100% coverage)
- [ ] All functions have Google-style docstrings
- [ ] No function exceeds 20 lines
- [ ] No global variables (except constants)
- [ ] All constitution principles satisfied

**Functional Requirements**:
- [ ] All FR-001 through FR-020 implemented and verified
- [ ] All user stories (US1, US2, US3) acceptance scenarios pass
- [ ] All edge cases handled per spec

**Performance**:
- [ ] Startup completes in < 500ms
- [ ] All operations complete in < 100ms with 100 tasks
- [ ] All operations complete in < 100ms with 1000 tasks
- [ ] Memory usage < 50MB with 100 tasks

**Cross-Platform**:
- [ ] Tested on Windows WSL2 (Ubuntu 22.04)
- [ ] Tested on macOS 14+
- [ ] Tested on Linux (Ubuntu 22.04)

**Error Handling**:
- [ ] No stack traces shown to users
- [ ] All error messages include actionable guidance
- [ ] Application never crashes on invalid input

### Output Validation

**Format Validation**:
- Task list displays in table format with headers
- Status icons (✓/✗) displayed correctly
- Tasks sorted newest-first

**Requirements Validation**:
- All 20 functional requirements testable manually
- Success criteria SC-001 through SC-010 measurable

**Safety Validation**:
- No code injection possible through user input
- No unhandled exceptions in normal operation

---

## Architectural Decision Records (ADR)

### ADR Significance Test

**Decision 1: In-Memory Dictionary Storage**
- **Impact**: Long-term (affects all CRUD operations, data persistence model)
- **Alternatives**: List-based storage, database (SQLite), file-based JSON
- **Scope**: Cross-cutting (affects Storage, TodoManager, performance)

**Result**: ✅ Meets ADR criteria

**Decision 2: Three-Layer Architecture**
- **Impact**: Long-term (affects all future features, testing strategy)
- **Alternatives**: Single-file script, two-layer (UI + combined logic/data)
- **Scope**: Cross-cutting (affects all components, influences system design)

**Result**: ✅ Meets ADR criteria

**Decision 3: Frozen Dataclass for Task Model**
- **Impact**: Long-term (affects task modification patterns, data integrity)
- **Alternatives**: Mutable dataclass, plain dict, NamedTuple
- **Scope**: Cross-cutting (affects all task operations, storage implementation)

**Result**: ✅ Meets ADR criteria

📋 **Architectural decisions detected**:
1. **In-memory dictionary-based storage with auto-incrementing IDs**
2. **Three-layer architecture (Presentation, Business Logic, Data)**
3. **Frozen dataclass for immutable Task model with copy-on-update pattern**

Document reasoning and tradeoffs? Run `/sp.adr phase1-architecture-decisions`

---

## Dependencies and Integration Points

### Internal Dependencies

```text
main.py
  ├── cli.py
  │   ├── todo_manager.py
  │   │   ├── storage.py
  │   │   │   └── models.py (Task)
  │   │   └── validators.py
  │   └── display.py
  │       └── models.py (Task)
  └── models.py (exceptions)
```

**Dependency Rules**:
- UI layer depends on Business Logic layer
- Business Logic layer depends on Data layer
- Data layer has no dependencies (bottom of stack)
- No circular dependencies

### External Dependencies

**Runtime**:
- Python 3.13+ standard library only
  - `dataclasses` (Task model)
  - `datetime` (timestamps)
  - `typing` (type hints)
  - `signal` (Ctrl+C handling)

**Development**:
- UV package manager (project management)
- pytest (future testing, not in Phase I)

**Platform**:
- UTF-8 compatible terminal
- Standard I/O streams (stdin, stdout, stderr)

---

## Deployment and Rollout

### Installation

**Prerequisites**:
1. Python 3.13+ installed
2. UV package manager installed

**Installation Steps**:
```bash
cd phase1
uv sync
uv run python src/main.py
```

### Rollback Strategy

**N/A for Phase I** (no persistent data, no versioning)

### Feature Flags

**N/A for Phase I** (all features enabled by default)

---

## Observability

### Logging Strategy

**Phase I**: No logging (direct user feedback via CLI)

**Future Phases**:
- Log all operations to file (add.log, update.log, delete.log)
- Include timestamps, operation type, success/failure

### Metrics

**Manual Metrics** (observed during usage):
- Task count per session
- Operations per session
- Error rate (failed operations / total operations)

**Future Metrics**:
- Average task completion time
- Most common operations
- Error types distribution

### Monitoring

**Phase I**: Manual observation during usage

**Future Phases**:
- Startup time monitoring
- Operation latency tracking (p50, p95, p99)
- Memory usage tracking

---

## Implementation Phases

### Phase 0: Research & Planning ✅
**Status**: Complete (this document)
**Outputs**: plan.md, research.md (next step)

### Phase 1: Design Artifacts 🔄
**Status**: In Progress
**Outputs**:
- data-model.md (Task entity specification)
- contracts/ (TodoManager, Storage, Validators interfaces)
- quickstart.md (Getting started guide)

### Phase 2: Task Breakdown ⏳
**Status**: Not Started
**Command**: `/sp.tasks`
**Output**: tasks.md (granular implementation tasks)

### Phase 3: Implementation ⏳
**Status**: Not Started
**Command**: `/sp.implement`
**Output**: Source code in `phase1/src/`

---

## Follow-Up Tasks

1. **Create research.md**: Document technology choices and best practices
2. **Create data-model.md**: Define Task entity and relationships
3. **Create contracts/**: Write interface specifications for all components
4. **Create quickstart.md**: User guide for getting started
5. **Update agent context**: Run `.specify/scripts/bash/update-agent-context.sh claude`
6. **Re-evaluate Constitution Check**: Verify no violations introduced during design

---

## References

- **Feature Specification**: `/phase1/specs/001-todo-console-app/spec.md`
- **Constitution**: `/phase1/.specify/memory/constitution.md`
- **User Stories**: See spec.md sections User Story 1, 2, 3
- **Success Criteria**: See spec.md section SC-001 through SC-010
