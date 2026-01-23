# Data Model: Phase I Todo Console App

**Feature**: Todo Console App (Phase I)
**Date**: 2026-01-02
**Status**: Design Complete

## Overview

This document defines the data model for the Phase I Todo Console App. The model consists of a single entity (Task) with supporting custom exception types. All data structures follow constitutional principles: immutability by default, full type safety, and clear separation of concerns.

## Entity: Task

### Purpose

Represents a single todo item with all associated metadata. Tasks are immutable once created - any modification creates a new Task instance (copy-on-update pattern).

### Attributes

| Attribute | Type | Constraints | Description |
|-----------|------|-------------|-------------|
| `id` | `int` | Positive integer, unique, auto-assigned | Unique identifier for the task (1, 2, 3, ...) |
| `title` | `str` | 1-200 characters, non-empty, trimmed | User-visible task title |
| `description` | `str` | 0-1000 characters, trimmed | Optional detailed description of the task |
| `completed` | `bool` | True or False | Task completion status (default: False for new tasks) |
| `created_at` | `datetime` | UTC timestamp, auto-assigned | Timestamp when task was created (for sorting) |

### Type Definition

```python
from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class Task:
    """Immutable task entity.

    Attributes:
        id: Unique task identifier (auto-assigned)
        title: Task title (1-200 characters)
        description: Task description (0-1000 characters)
        completed: Completion status (True = complete, False = incomplete)
        created_at: Creation timestamp (UTC, for sorting newest-first)
    """
    id: int
    title: str
    description: str
    completed: bool
    created_at: datetime

    def to_dict(self) -> dict[str, Any]:
        """Serialize task to dictionary.

        Returns:
            Dictionary with all task attributes, datetime as ISO string

        Example:
            {
                "id": 1,
                "title": "Buy milk",
                "description": "At the grocery store",
                "completed": False,
                "created_at": "2026-01-02T14:30:00"
            }
        """
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "completed": self.completed,
            "created_at": self.created_at.isoformat()
        }

    def __str__(self) -> str:
        """Human-readable string representation.

        Returns:
            Formatted string with task details

        Example:
            "[1] ✗ Buy milk - At the grocery store"
        """
        status = "✓" if self.completed else "✗"
        desc = f" - {self.description}" if self.description else ""
        return f"[{self.id}] {status} {self.title}{desc}"
```

### Invariants

1. **Immutability**: Once created, Task attributes cannot be modified
2. **ID Uniqueness**: No two tasks share the same ID within a session
3. **ID Persistence**: Task IDs are never reused, even after deletion
4. **Title Non-Empty**: Title is always non-empty after validation (enforced by validators)
5. **Description Length**: Description never exceeds 1000 characters (enforced by validators)
6. **Timestamp Monotonicity**: created_at timestamp reflects actual creation time

### State Transitions

Tasks have one mutable aspect: completion status. However, due to immutability, status changes create new Task instances.

```text
┌──────────────┐
│   NEW TASK   │  (created_at = now, completed = False)
└──────┬───────┘
       │
       ├───── toggle_complete() ────→ ┌──────────────┐
       │                               │  COMPLETED   │
       │                               │ (new Task)   │
       │                               └──────┬───────┘
       │                                      │
       │                                      └───── toggle_complete() ────→ INCOMPLETE
       │
       ├───── update_task() ────→ ┌──────────────┐
       │                           │   UPDATED    │
       │                           │  (new Task)  │
       │                           └──────────────┘
       │
       └───── delete_task() ────→ [REMOVED FROM STORAGE]
```

### Copy-on-Update Pattern

Because Task is immutable (`frozen=True`), updates create new instances:

```python
from dataclasses import replace

# Original task
task = Task(id=1, title="Old Title", description="...", completed=False, created_at=now)

# Update title (creates new Task instance)
updated_task = replace(task, title="New Title")

# Original task unchanged (immutability guarantee)
assert task.title == "Old Title"
assert updated_task.title == "New Title"
assert task.id == updated_task.id  # ID preserved
```

---

## Exception Types

### Purpose

Custom exceptions provide structured error handling with contextual information for user-friendly error messages.

### Exception Hierarchy

```text
Exception (built-in)
    └── TodoAppError (base)
            ├── TaskNotFoundError
            └── ValidationError
```

### TodoAppError (Base)

```python
class TodoAppError(Exception):
    """Base exception for all todo app errors.

    All custom exceptions inherit from this base class,
    allowing catch-all handling while distinguishing from
    system exceptions (KeyError, ValueError, etc.).
    """
    pass
```

**Usage**: Catch-all for application-specific errors
**When Raised**: Never directly raised, only subclasses

---

### TaskNotFoundError

```python
class TaskNotFoundError(TodoAppError):
    """Raised when a task ID does not exist in storage.

    Attributes:
        task_id: The requested task ID that was not found
        available_ids: List of valid task IDs currently in storage
    """
    def __init__(self, task_id: int, available_ids: list[int]):
        self.task_id = task_id
        self.available_ids = available_ids
        super().__init__(f"Task ID {task_id} not found")
```

**When Raised**:
- get_task(task_id) when task_id doesn't exist
- update_task(task_id, ...) when task_id doesn't exist
- delete_task(task_id) when task_id doesn't exist
- toggle_complete(task_id) when task_id doesn't exist

**Example Usage**:
```python
try:
    task = manager.get_task(99)
except TaskNotFoundError as e:
    print(f"Error: Task ID {e.task_id} not found.")
    print(f"Available task IDs: {', '.join(map(str, e.available_ids))}")
    print("Use 'View Tasks' to see all tasks.")
```

**User-Facing Message**:
```text
Error: Task ID 99 not found.
Available task IDs: 1, 2, 3, 5, 8
Use 'View Tasks' to see all tasks.
```

---

### ValidationError

```python
class ValidationError(TodoAppError):
    """Raised when user input fails validation.

    Attributes:
        field: Name of the field that failed validation (e.g., "title", "task_id")
        message: User-friendly error message explaining the failure
    """
    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")
```

**When Raised**:
- validate_title() when title is empty, whitespace-only, or > 200 characters
- validate_description() when description > 1000 characters (with truncation)
- validate_task_id() when task_id is not a positive integer

**Example Usage**:
```python
try:
    title = validate_title("")
except ValidationError as e:
    print(f"Error: {e.message}")
    print("Please provide a valid title (1-200 characters).")
```

**User-Facing Messages**:
```text
Error: Title cannot be empty or whitespace-only.
Please provide a valid title (1-200 characters).

Error: Title cannot exceed 200 characters.
Please provide a valid title (1-200 characters).

Error: Invalid task ID. Please enter a number.
```

---

## Data Relationships

### Entity Relationship Diagram

```text
┌─────────────────────────────────────┐
│           Storage                   │
│  (In-Memory Dictionary)             │
│                                     │
│  _tasks: dict[int, Task]            │
│  _next_id: int                      │
│                                     │
│  Manages 0..* Tasks                 │
└────────────────┬────────────────────┘
                 │
                 │ 1:N relationship
                 │
                 ▼
┌─────────────────────────────────────┐
│             Task                    │
│  (Immutable Data Entity)            │
│                                     │
│  id: int                            │
│  title: str                         │
│  description: str                   │
│  completed: bool                    │
│  created_at: datetime               │
└─────────────────────────────────────┘
```

**Cardinality**: One Storage → Many Tasks (0..*)
**Multiplicity**: Each Task belongs to exactly one Storage instance (1:1)
**Lifecycle**: Tasks created/deleted through Storage, never exist independently

---

## Storage Structure

### In-Memory Dictionary

**Type**: `dict[int, Task]`
**Key**: Task ID (unique integer, auto-incrementing)
**Value**: Task object (immutable dataclass)

**Structure**:
```python
{
    1: Task(id=1, title="Buy milk", description="...", completed=False, created_at=...),
    2: Task(id=2, title="Call mom", description="", completed=True, created_at=...),
    5: Task(id=5, title="Finish project", description="...", completed=False, created_at=...)
}
```

**Note**: IDs 3 and 4 missing (deleted tasks, IDs never reused)

### ID Generation Strategy

**Auto-Increment Counter**: `_next_id` starts at 1, increments after each task creation

**Algorithm**:
```python
def generate_id(self) -> int:
    """Generate next unique task ID.

    Returns:
        Next auto-incrementing integer ID (1, 2, 3, ...)

    Note:
        IDs are never reused, even after deletion.
    """
    current_id = self._next_id
    self._next_id += 1
    return current_id
```

**Sequence Example**:
```text
Initial: _next_id = 1
Add Task → ID 1 assigned, _next_id = 2
Add Task → ID 2 assigned, _next_id = 3
Delete Task 1
Add Task → ID 3 assigned, _next_id = 4  (ID 1 NOT reused)
```

---

## Data Constraints

### Validation Rules

| Field | Rule | Enforced By | Error Message |
|-------|------|-------------|---------------|
| `id` | Positive integer | Storage (generate_id) | N/A (auto-assigned) |
| `id` | Unique | Storage (dict keys) | N/A (enforced by dict) |
| `title` | 1-200 characters | Validators (validate_title) | "Title cannot be empty or whitespace-only" |
| `title` | Non-empty | Validators (validate_title) | "Title cannot be empty or whitespace-only" |
| `title` | Not whitespace-only | Validators (validate_title) | "Title cannot be empty or whitespace-only" |
| `description` | Max 1000 characters | Validators (validate_description) | "Description truncated to 1000 characters" |
| `completed` | Boolean (True/False) | Python type system | N/A (type-enforced) |
| `created_at` | Valid datetime | Python datetime module | N/A (auto-assigned) |

### Sanitization Rules

| Field | Sanitization | Applied By |
|-------|--------------|------------|
| `title` | Strip leading/trailing whitespace | validate_title() |
| `description` | Strip leading/trailing whitespace | validate_description() |
| `description` | Truncate to 1000 chars if exceeded | validate_description() |

---

## Data Flow

### Task Creation Flow

```text
1. User provides title and optional description
   ↓
2. CLI calls validate_title(title) → sanitized title or ValidationError
   ↓
3. CLI calls validate_description(description) → sanitized description
   ↓
4. TodoManager.add_task(title, description)
   ↓
5. Storage.generate_id() → new unique ID
   ↓
6. Create Task(id, title, description, completed=False, created_at=now())
   ↓
7. Storage.save(task) → add to _tasks dict
   ↓
8. Return Task object to CLI
```

### Task Update Flow

```text
1. User provides task ID and new title/description
   ↓
2. CLI calls validate_task_id(input) → int or ValidationError
   ↓
3. CLI calls validate_title/description if provided → sanitized values
   ↓
4. TodoManager.update_task(task_id, title, description)
   ↓
5. Storage.get(task_id) → existing Task or None
   ↓
6. If None → raise TaskNotFoundError(task_id, available_ids)
   ↓
7. Create new Task with updated fields (dataclasses.replace)
   ↓
8. Storage.save(updated_task) → replace in _tasks dict
   ↓
9. Return updated Task object to CLI
```

### Task Deletion Flow

```text
1. User provides task ID
   ↓
2. CLI calls validate_task_id(input) → int or ValidationError
   ↓
3. TodoManager.delete_task(task_id)
   ↓
4. Storage.get(task_id) → verify task exists
   ↓
5. If None → raise TaskNotFoundError(task_id, available_ids)
   ↓
6. Storage.delete(task_id) → remove from _tasks dict
   ↓
7. Return True (success) to CLI
```

---

## Data Persistence

### Phase I: In-Memory Only

**Lifetime**: Application session (startup to exit)
**Persistence**: None (all data lost on exit)
**Scope**: Single Storage instance per application run

**State Lifecycle**:
```text
Application Start
    ↓
Storage() created → _tasks = {}, _next_id = 1
    ↓
User adds/updates/deletes tasks → _tasks modified
    ↓
Application Exit (Ctrl+C or Exit command)
    ↓
All data discarded (garbage collected)
```

### Future Phases: File Persistence (Out of Scope)

**Phase II Considerations** (for reference only):
- Serialize tasks to JSON file on each change
- Load tasks from JSON file on startup
- Handle file corruption gracefully
- Maintain ID sequence across sessions

---

## Data Integrity

### Invariants Maintained

1. **ID Uniqueness**: Enforced by dict keys (Python guarantees unique keys)
2. **ID Monotonicity**: `_next_id` only increments, never decrements
3. **Immutability**: Task objects cannot be modified after creation
4. **Validation**: All user inputs validated before creating Task objects
5. **Atomicity**: Each operation (add/update/delete) is atomic (no partial updates)

### Integrity Checks

**On Add**:
- Validate title (1-200 chars, non-empty)
- Validate description (max 1000 chars)
- Assign unique ID (via generate_id)
- Set completed = False (default)
- Set created_at = now (UTC)

**On Update**:
- Verify task exists (raise TaskNotFoundError if not)
- Validate new title/description if provided
- Create new Task with updated fields (immutability)
- Replace in storage (atomic dict operation)

**On Delete**:
- Verify task exists (raise TaskNotFoundError if not)
- Remove from storage (atomic dict operation)
- Do NOT reuse deleted ID

---

## Performance Considerations

### Memory Usage

**Estimated Task Size**:
- id: 28 bytes (Python int object)
- title: 50-250 bytes (average 100 bytes, depends on length)
- description: 0-1000 bytes (average 200 bytes)
- completed: 28 bytes (Python bool object)
- created_at: 48 bytes (Python datetime object)
- **Total per task**: ~400 bytes average, ~1300 bytes maximum

**Storage Overhead**:
- Dict: 240 bytes base + 24 bytes per entry
- Task references: 8 bytes per pointer

**Capacity Analysis**:
| Task Count | Memory Usage (Est.) | Meets Requirement? |
|------------|---------------------|---------------------|
| 10 tasks | ~4 KB | ✅ Yes (<< 50MB) |
| 100 tasks | ~40 KB | ✅ Yes (<< 50MB) |
| 1000 tasks | ~400 KB | ✅ Yes (<< 50MB) |

### Lookup Performance

**Get by ID**: O(1) average case (dict lookup)
**Get All**: O(n) where n = task count (dict.values())
**Sort**: O(n log n) where n = task count (Python's Timsort)

**Performance Budget**:
- get_task(id): ~0.1 ms (dict lookup)
- get_all_tasks(): ~10 ms for 1000 tasks (iteration + sort)
- add_task(): ~0.1 ms (dict insert)
- update_task(): ~0.2 ms (dict lookup + replace)
- delete_task(): ~0.1 ms (dict delete)

All operations well under 100ms requirement.

---

## Type Definitions Reference

### Complete Type Signatures

```python
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any

# === Data Model ===

@dataclass(frozen=True)
class Task:
    id: int
    title: str
    description: str
    completed: bool
    created_at: datetime

    def to_dict(self) -> dict[str, Any]: ...
    def __str__(self) -> str: ...

# === Exceptions ===

class TodoAppError(Exception): ...

class TaskNotFoundError(TodoAppError):
    task_id: int
    available_ids: list[int]
    def __init__(self, task_id: int, available_ids: list[int]): ...

class ValidationError(TodoAppError):
    field: str
    message: str
    def __init__(self, field: str, message: str): ...

# === Storage ===

class Storage:
    _tasks: dict[int, Task]
    _next_id: int

    def __init__(self) -> None: ...
    def save(self, task: Task) -> None: ...
    def get(self, task_id: int) -> Task | None: ...
    def get_all(self) -> list[Task]: ...
    def delete(self, task_id: int) -> bool: ...
    def generate_id(self) -> int: ...
```

---

## Examples

### Example 1: Creating a New Task

```python
from datetime import datetime

# Generate ID and create task
task_id = storage.generate_id()  # Returns 1
task = Task(
    id=task_id,
    title="Buy groceries",
    description="Milk, eggs, bread",
    completed=False,
    created_at=datetime.now()
)

# Save to storage
storage.save(task)

# Result:
# Task(id=1, title="Buy groceries", description="Milk, eggs, bread",
#      completed=False, created_at=datetime(2026, 1, 2, 14, 30, 0))
```

### Example 2: Updating a Task

```python
# Retrieve existing task
task = storage.get(1)  # Task(id=1, title="Buy groceries", ...)

# Update title (creates new Task instance)
updated_task = replace(task, title="Buy groceries at Whole Foods")

# Save updated task (replaces old task in storage)
storage.save(updated_task)

# Result:
# Original task unchanged (immutability)
# Storage now contains updated task
```

### Example 3: Handling Task Not Found

```python
try:
    task = storage.get(99)
    if task is None:
        available_ids = [t.id for t in storage.get_all()]
        raise TaskNotFoundError(99, available_ids)
except TaskNotFoundError as e:
    print(f"Error: Task ID {e.task_id} not found.")
    print(f"Available task IDs: {', '.join(map(str, e.available_ids))}")
```

---

## Summary

The data model is intentionally simple:
- **Single entity**: Task (immutable, type-safe)
- **Single storage**: Dictionary-based (O(1) lookups)
- **Custom exceptions**: Structured error handling
- **No relationships**: No foreign keys, no joins (Phase I scope)

This design satisfies all constitutional principles:
- ✅ Immutability by default (frozen dataclass)
- ✅ Type safety (full type annotations)
- ✅ Single responsibility (Task = data only, no logic)
- ✅ Testable (pure data structures)
- ✅ Performance (dict operations O(1))

**Next Steps**: Create interface contracts for TodoManager, Storage, and Validators components.
