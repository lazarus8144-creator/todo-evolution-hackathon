# Research & Technology Decisions: Phase I Todo Console App

**Feature**: Todo Console App (Phase I)
**Date**: 2026-01-02
**Status**: Complete

## Executive Summary

All technology decisions for Phase I are dictated by the constitution and specification requirements. No unknowns remain - all choices are predetermined and justified. This document consolidates the research findings and rationale for each decision.

## Technology Stack

### Python 3.13+

**Decision**: Use Python 3.13 or higher as the exclusive runtime
**Rationale**:
- Required by constitution (Technology Constraints)
- Modern type hint syntax (`|` union operator, `list[T]` instead of `List[T]`)
- Improved performance over 3.12 and earlier
- Better error messages and debugging support

**Alternatives Considered**: None (constitutional requirement)
**Best Practices**:
- Use `#!/usr/bin/env python3` shebang for cross-platform compatibility
- Specify `requires-python = ">=3.13"` in pyproject.toml
- Leverage new syntax: `def func(x: int | None)` instead of `Optional[int]`

---

### Standard Library Only (No External Dependencies)

**Decision**: Use only Python standard library for core functionality
**Rationale**:
- Constitutional requirement (Technology Constraints)
- Zero external dependencies simplifies deployment
- Reduces attack surface (security)
- Faster startup time (no package imports)
- Eliminates dependency management issues

**Alternatives Considered**: None (constitutional requirement)
**Standard Library Modules Used**:
- `dataclasses`: For immutable Task model with frozen=True
- `datetime`: For task creation timestamps
- `typing`: For complete type annotations (list, dict, Any, etc.)
- `signal`: For graceful Ctrl+C handling (SIGINT)
- `sys`: For stdin/stdout/stderr access

---

### UV Package Manager

**Decision**: Use UV for project and dependency management
**Rationale**:
- Modern, fast Python package manager (Rust-based)
- Replaces pip, virtualenv, and poetry in one tool
- Faster dependency resolution than pip
- Built-in virtual environment management
- Compatible with pyproject.toml standard

**Alternatives Considered**:
- **pip + venv**: Traditional but slower, manual venv management
- **Poetry**: Feature-rich but heavyweight for Phase I
- **pipenv**: Slower, less actively maintained

**Best Practices**:
- Use `uv sync` to install dependencies
- Use `uv run python src/main.py` to run application
- Define all metadata in pyproject.toml (PEP 621)

---

## Data Storage

### In-Memory Dictionary-Based Storage

**Decision**: Use Python dict with integer keys (task IDs) and Task values
**Rationale**:
- **O(1) lookup by ID** (meets <100ms performance requirement)
- **Simple implementation** (no file I/O, no database setup)
- **Constitutional requirement** (in-memory only, Phase I constraint)
- **Auto-incrementing IDs** trivial to implement with counter
- **Cross-platform** (no file system dependencies)

**Alternatives Considered**:
1. **List-based storage**
   - **Rejected**: O(n) lookup by ID (linear search), fails performance requirement
   - **Would require**: Scanning entire list for each get/update/delete operation
2. **SQLite database**
   - **Rejected**: Phase I explicitly excludes persistent storage
   - **Overkill**: Adds complexity for in-memory requirements
3. **File-based JSON**
   - **Rejected**: Phase I requirement is in-memory only
   - **Performance**: File I/O would violate <100ms requirement

**Implementation Pattern**:
```python
class Storage:
    def __init__(self):
        self._tasks: dict[int, Task] = {}  # ID → Task mapping
        self._next_id: int = 1             # Auto-increment counter
```

**Trade-offs**:
- **Pros**: Fast, simple, no external dependencies
- **Cons**: Data lost on exit (acceptable per Phase I spec)

---

### Frozen Dataclass for Task Model

**Decision**: Use `@dataclass(frozen=True)` for Task entity
**Rationale**:
- **Immutability by default** (constitutional principle IV)
- **Type safety** (constitutional principle II)
- **Automatic __init__, __repr__, __eq__** (reduces boilerplate)
- **Prevents accidental modification** (safer than mutable dict)

**Alternatives Considered**:
1. **Mutable dataclass** (`frozen=False`)
   - **Rejected**: Violates constitutional immutability principle
   - **Risk**: Accidental in-place modification breaks data integrity
2. **Plain dictionary**
   - **Rejected**: No type safety, no attribute access, error-prone
   - **Example**: `task["title"]` vs `task.title` (typos undetected)
3. **NamedTuple**
   - **Rejected**: Cannot add methods easily, less flexible for future changes

**Implementation Pattern**:
```python
from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class Task:
    id: int
    title: str
    description: str
    completed: bool
    created_at: datetime
```

**Copy-on-Update Pattern** (for immutability):
```python
# Update task title
updated_task = Task(
    id=task.id,
    title="New Title",
    description=task.description,
    completed=task.completed,
    created_at=task.created_at
)
```

Or using `dataclasses.replace()`:
```python
from dataclasses import replace
updated_task = replace(task, title="New Title")
```

---

## Architecture Patterns

### Three-Layer Architecture

**Decision**: Strict separation into Presentation, Business Logic, and Data layers
**Rationale**:
- **Constitutional requirement** (Principle I: Separation of Concerns)
- **Testability**: Each layer independently testable
- **Maintainability**: Clear boundaries, single responsibility
- **Scalability**: Easy to swap implementations (e.g., add persistence later)

**Layer Responsibilities**:
1. **Presentation Layer** (`cli.py`, `display.py`, `main.py`)
   - User input/output only
   - No business logic
   - No direct data access
2. **Business Logic Layer** (`todo_manager.py`, `validators.py`)
   - Task operations (CRUD)
   - Validation rules
   - No I/O operations
3. **Data Layer** (`models.py`, `storage.py`)
   - Data structures (Task)
   - Storage operations (CRUD)
   - No business logic

**Alternatives Considered**:
1. **Single-file script**
   - **Rejected**: Violates separation of concerns, unmaintainable
2. **Two-layer** (UI + combined logic/data)
   - **Rejected**: Tight coupling between business logic and data access

**Best Practices**:
- **Dependency Direction**: Presentation → Business Logic → Data (one-way)
- **Dependency Injection**: Pass Storage to TodoManager, TodoManager to CLI
- **No Circular Dependencies**: Enforced by layer boundaries

---

### Dependency Injection

**Decision**: Inject dependencies at application startup in main.py
**Rationale**:
- **Testability**: Easy to inject mock storage for testing
- **No Global State**: Violates constitutional principle VII
- **Single Responsibility**: Each component doesn't create its dependencies
- **Explicit Dependencies**: Clear what each component needs

**Implementation**:
```python
def main() -> None:
    storage = Storage()           # Create dependencies
    manager = TodoManager(storage) # Inject storage
    cli = CLI(manager)             # Inject manager
    cli.run()                      # Start application
```

**Alternatives Considered**:
1. **Global variables**
   - **Rejected**: Constitutional violation (Code Quality Gates)
2. **Singleton pattern**
   - **Rejected**: Hidden dependencies, hard to test, unnecessary complexity
3. **Service locator**
   - **Rejected**: Implicit dependencies, harder to understand

---

## Error Handling

### Custom Exception Hierarchy

**Decision**: Define TodoAppError base class with specific subclasses
**Rationale**:
- **Constitutional requirement** (Principle V: Input Validation and Error Handling)
- **User-friendly messages**: Never show stack traces
- **Structured error handling**: Catch specific exceptions, provide context
- **Type safety**: Explicit exception types in function signatures

**Exception Hierarchy**:
```python
class TodoAppError(Exception):
    """Base exception for all todo app errors."""

class TaskNotFoundError(TodoAppError):
    """Raised when a task ID does not exist."""
    def __init__(self, task_id: int, available_ids: list[int]):
        self.task_id = task_id
        self.available_ids = available_ids

class ValidationError(TodoAppError):
    """Raised when user input fails validation."""
    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
```

**Alternatives Considered**:
1. **Built-in exceptions** (ValueError, KeyError)
   - **Rejected**: Generic, no custom context, confusing for users
2. **Error codes** (return tuples)
   - **Rejected**: Less Pythonic, harder to trace, no stack unwinding

**Best Practices**:
- **Catch at CLI layer**: All exceptions caught and converted to user messages
- **Include context**: TaskNotFoundError includes available IDs
- **Actionable messages**: Tell user what to do next

---

## Validation Strategy

### Pure Functions for Validation

**Decision**: Implement validators as pure functions (no side effects)
**Rationale**:
- **Testability**: Easy to test without mocking
- **Reusability**: Can be used anywhere without state concerns
- **Constitutional principle VII**: Test-driven boundaries
- **Predictability**: Same input always produces same output

**Validation Functions**:
```python
def validate_title(title: str) -> str:
    """Validate title: 1-200 chars, non-empty, not whitespace-only."""
    sanitized = title.strip()
    if not sanitized:
        raise ValidationError("title", "Title cannot be empty or whitespace-only")
    if len(sanitized) > 200:
        raise ValidationError("title", "Title cannot exceed 200 characters")
    return sanitized

def validate_task_id(task_id: Any) -> int:
    """Validate task ID: must be positive integer."""
    try:
        id_int = int(task_id)
        if id_int < 1:
            raise ValidationError("task_id", "Task ID must be a positive integer")
        return id_int
    except (ValueError, TypeError):
        raise ValidationError("task_id", "Invalid task ID. Please enter a number.")
```

**Alternatives Considered**:
1. **Validation in TodoManager methods**
   - **Rejected**: Duplicates validation logic, harder to test
2. **Validation in Task model**
   - **Rejected**: Mixes data and validation concerns, violates SRP

---

## User Interface

### Numbered Menu System

**Decision**: Use numbered menu for all operations (1-6)
**Rationale**:
- **Spec requirement** (FR-014: numbered menu interface)
- **User-friendly**: Easier than remembering commands
- **Cross-platform**: Works on any terminal (no special keys)
- **Clear**: Explicit list of available actions

**Menu Example**:
```text
=== Todo Console App ===

1. Add Task
2. View Tasks
3. Update Task
4. Mark Complete/Incomplete
5. Delete Task
6. Exit

Select an option (1-6):
```

**Alternatives Considered**:
1. **Command-line arguments** (`todo add "Task title"`)
   - **Rejected**: Phase I out of scope (spec section: Out of Scope)
2. **Text commands** (`add`, `list`, `delete`)
   - **Rejected**: More typing, harder for new users, typo-prone

---

### Plain Text Formatting (No ANSI Colors)

**Decision**: Use basic ASCII + Unicode status icons (✓/✗) only
**Rationale**:
- **Cross-platform compatibility** (Windows, macOS, Linux terminals)
- **Terminal compatibility** (not all terminals support ANSI)
- **Risk mitigation**: Avoid formatting issues (see Risk 3 in plan.md)
- **Simplicity**: Meets constitutional principle "Start simple"

**Formatting Conventions**:
- Status: ✓ (complete) or ✗ (incomplete)
- Tables: ASCII art borders
- No colors, no bold/italic

**Future Enhancement** (Phase II+):
- Add `--plain` flag to disable Unicode
- Detect terminal capabilities and enable colors if supported

---

## Performance Optimizations

### O(1) Task Lookup with Dictionary

**Decision**: Use dict for task storage (not list)
**Rationale**:
- **Performance requirement**: < 100ms for all operations
- **Dict lookup**: O(1) average case (vs list O(n))
- **At scale**: 1000 tasks, dict = instant, list = linear scan

**Performance Analysis**:
| Operation | Dict | List | Requirement | Pass? |
|-----------|------|------|-------------|-------|
| Get by ID | O(1) | O(n) | < 100ms | ✅ Yes |
| Add | O(1) | O(1) | < 100ms | ✅ Yes |
| Delete | O(1) | O(n) | < 100ms | ✅ Yes |
| Get All | O(n) | O(n) | < 100ms | ✅ Yes (n≤1000) |

**Sort on Retrieval** (not on insert):
```python
def get_all(self) -> list[Task]:
    tasks = list(self._tasks.values())
    return sorted(tasks, key=lambda t: t.created_at, reverse=True)
```

**Rationale**: Sorting 1000 items is O(n log n) ≈ 10,000 operations, well under 100ms threshold.

---

## Type Safety

### Modern Python Type Hints (3.13+ Syntax)

**Decision**: Use Python 3.13+ type hint syntax throughout
**Rationale**:
- **Constitutional requirement** (Principle II: Type Safety)
- **Self-documentation**: Function signatures describe inputs/outputs
- **IDE support**: Autocomplete, error detection
- **Refactoring safety**: Type changes caught early

**Modern Syntax**:
```python
# Old (Python 3.9)
from typing import List, Dict, Optional, Union
def func(x: Optional[int]) -> List[str]: ...

# New (Python 3.13)
def func(x: int | None) -> list[str]: ...
```

**Type Annotations Required**:
- All function parameters
- All return types
- Complex types use type aliases

**Example**:
```python
from typing import Any

def add_task(self, title: str, description: str = "") -> Task:
    """Add a new task with validated inputs."""
    ...

def get_task(self, task_id: int) -> Task:
    """Retrieve task by ID or raise TaskNotFoundError."""
    ...
```

---

## Testing Strategy

### Manual Testing for Phase I

**Decision**: No automated tests in Phase I, manual validation only
**Rationale**:
- **Spec requirement**: Testing deferred to Phase II+
- **Focus on design**: Testable architecture more important than tests
- **Constitution compliance**: Code structured for testability (injectable dependencies, pure functions)

**Manual Test Plan**:
1. Add 10 tasks
2. View tasks (verify newest-first order)
3. Update task #5 title
4. Mark task #3 complete
5. Delete task #7
6. Verify error messages for invalid IDs
7. Test with 1000 tasks (performance)
8. Test Ctrl+C exit
9. Test empty title validation
10. Test description truncation (> 1000 chars)

**Future Testing** (Phase II+):
- Unit tests for validators (pure functions)
- Unit tests for TodoManager (with mock Storage)
- Integration tests for CLI (with mock manager)

---

## Platform Compatibility

### UTF-8 Encoding

**Decision**: Explicitly set UTF-8 encoding for all I/O
**Rationale**:
- **Cross-platform**: Windows default is cp1252, macOS/Linux is UTF-8
- **Unicode support**: Status icons (✓/✗) require UTF-8
- **Spec assumption**: UTF-8 encoding for all text input/output

**Implementation**:
```python
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stdin.reconfigure(encoding='utf-8')
```

Or use environment variable:
```bash
export PYTHONIOENCODING=utf-8
```

---

### Ctrl+C Handling

**Decision**: Catch SIGINT signal and exit gracefully
**Rationale**:
- **User experience**: No stack trace on Ctrl+C
- **Spec requirement**: Graceful exit via Ctrl+C (FR-015)
- **Constitutional requirement**: Never show stack traces to users

**Implementation**:
```python
import signal
import sys

def signal_handler(sig, frame):
    print("\n\nGoodbye! Your tasks have been lost (in-memory storage).")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
```

---

## Code Organization

### File Structure

**Decision**: Flat src/ directory with clear module names
**Rationale**:
- **Simplicity**: Small project, no need for deep nesting
- **Constitutional principle**: Start simple (VII)
- **Clear naming**: Module names describe purpose

**Structure**:
```text
src/
├── __init__.py          # Empty (package marker)
├── main.py              # Entry point (dependency injection)
├── cli.py               # CLI controller (Layer 1)
├── display.py           # Formatting functions (Layer 1)
├── todo_manager.py      # Business logic (Layer 2)
├── validators.py        # Validation functions (Layer 2)
├── models.py            # Task + exceptions (Layer 3)
└── storage.py           # In-memory storage (Layer 3)
```

**Alternatives Considered**:
1. **Nested directories** (`ui/`, `logic/`, `data/`)
   - **Rejected**: Over-engineering for 7 files
2. **Single file**
   - **Rejected**: Violates separation of concerns

---

## Documentation Strategy

### Google-Style Docstrings

**Decision**: Use Google-style docstrings for all public functions/classes
**Rationale**:
- **Constitutional requirement** (Principle VI: Self-Documenting Code)
- **Readability**: Clear sections (Args, Returns, Raises)
- **IDE support**: Most IDEs parse Google-style

**Template**:
```python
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
```

**Required Sections**:
- Args (if any parameters)
- Returns (if not None)
- Raises (if any exceptions)

---

## Research Conclusions

### All Technical Choices Resolved

**Status**: ✅ No unknowns remaining

All technology decisions are predetermined by:
1. **Constitution** (Python 3.13+, standard library only, immutability, type safety)
2. **Specification** (in-memory storage, <100ms performance, cross-platform)
3. **Best Practices** (dependency injection, pure functions, error handling)

**Next Steps**:
1. Proceed to Phase 1: Design Artifacts
   - Create data-model.md (Task entity specification)
   - Create contracts/ (interface files)
   - Create quickstart.md (user guide)
2. Re-evaluate Constitution Check after design
3. Proceed to Phase 2: Task Breakdown (`/sp.tasks`)

---

## References

- **Python 3.13 Docs**: https://docs.python.org/3.13/
- **PEP 585** (Standard Collections as Generics): `list[T]` instead of `List[T]`
- **PEP 604** (Union Operator): `int | None` instead of `Optional[int]`
- **PEP 681** (Dataclass Transform): `@dataclass(frozen=True)`
- **UV Documentation**: https://github.com/astral-sh/uv
