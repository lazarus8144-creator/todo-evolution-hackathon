<!--
Sync Impact Report:
- Version change: N/A → 1.0.0 (Initial ratification)
- Templates requiring updates:
  ✅ plan-template.md - Constitution Check section already references this file
  ✅ spec-template.md - Requirements align with functional requirements section
  ✅ tasks-template.md - Task organization aligns with architectural principles
- Follow-up TODOs: None
- Notes: Initial constitution for Todo Console App Phase I. Establishes foundation for in-memory Python CLI application with Claude Code development workflow.
-->

# Todo Console App (Phase I) Constitution

**Project**: Todo Console App (Phase I)
**Purpose**: Command-line todo management with in-memory storage
**Target Users**: Individual users managing personal tasks via CLI
**Development Model**: Claude Code-driven specification-based development

## Core Principles

### I. Separation of Concerns (NON-NEGOTIABLE)

The application MUST maintain strict separation between three layers:

- **UI Layer** (`src/cli/`): Command parsing, user interaction, output formatting
- **Business Logic Layer** (`src/services/`): Task operations, validation, business rules
- **Data Layer** (`src/models/`): In-memory storage, data structures, state management

**Rationale**: Clear boundaries prevent coupling, enable independent testing, and maintain code clarity. Each layer has a single responsibility and can evolve independently.

**Enforcement**:
- No business logic in CLI layer (only I/O and command routing)
- No direct data access from UI layer (must go through services)
- No I/O operations in business logic or data layer

### II. Type Safety (NON-NEGOTIABLE)

Every function, method, and class MUST include complete type hints:

- All function parameters MUST have type annotations
- All return types MUST be explicitly declared
- Complex types MUST use proper type aliases from `typing` module
- Type hints MUST be validated during development

**Rationale**: Type hints serve as inline documentation, catch errors early, enable better IDE support, and make refactoring safer.

**Enforcement**:
- Python 3.13+ type hint syntax required
- No use of `Any` type except when absolutely necessary (must be justified)
- Type checking during code review

### III. Single Responsibility Principle

Each class and function MUST have exactly one reason to change:

- **Maximum function length**: 20 lines (including docstrings, excluding blank lines)
- **Maximum function complexity**: One primary operation per function
- **Class cohesion**: All methods in a class must relate to a single concept

**Rationale**: Small, focused functions are easier to test, debug, understand, and reuse. They reduce cognitive load and increase maintainability.

**Enforcement**:
- Functions exceeding 20 lines must be decomposed into smaller helper functions
- Each function name must clearly describe its single purpose
- Code review must verify single responsibility

### IV. Immutability by Default

Data structures SHOULD be immutable unless mutation is required for performance:

- Use `dataclasses` with `frozen=True` for data models
- Prefer returning new instances over modifying existing ones
- Use tuples over lists for fixed collections
- Use `Final` type hint for constants

**Rationale**: Immutable data prevents accidental state changes, makes code easier to reason about, enables safer concurrent operations, and reduces debugging complexity.

**Exceptions**: In-memory task storage requires mutability for CRUD operations (justified by project constraints).

### V. Input Validation and Error Handling (NON-NEGOTIABLE)

All user-facing functions MUST validate inputs and handle errors gracefully:

- **Validate all inputs**: Check types, ranges, formats before processing
- **No stack traces to users**: Catch all exceptions and display user-friendly messages
- **Explicit error messages**: Tell users what went wrong and how to fix it
- **Sanitize inputs**: Prevent code injection through input validation

**Rationale**: Users should never see technical error details. Validation prevents data corruption and security vulnerabilities.

**Enforcement**:
- Every CLI command must have input validation
- All error paths must be tested
- Error messages must be actionable
- No generic "An error occurred" messages

### VI. Self-Documenting Code

Code MUST be self-explanatory through clear naming and structure:

- **Descriptive names**: Variables and functions must clearly indicate purpose
- **Docstrings required**: All public functions and classes must have docstrings
- **Docstring format**: Google-style docstrings with Args, Returns, Raises sections
- **No comments for simple code**: If code needs comments to be understood, refactor it
- **Comments for why, not what**: Document reasoning, not implementation

**Rationale**: Good naming and structure reduce the need for documentation. Code is read far more often than written.

**Standards**:
```python
def calculate_task_completion_rate(completed: int, total: int) -> float:
    """Calculate the percentage of completed tasks.

    Args:
        completed: Number of tasks marked as complete
        total: Total number of tasks

    Returns:
        Completion rate as a percentage (0.0 to 100.0)

    Raises:
        ValueError: If total is zero or negative
    """
```

### VII. Test-Driven Boundaries

While full TDD is not required for Phase I, testing boundaries MUST be clear:

- **Testable design**: Code must be structured to enable testing
- **No global state**: All state must be injectable or parameterized
- **Pure functions preferred**: Functions without side effects when possible
- **Test data separation**: Test fixtures must be clearly separated from production code

**Rationale**: Even without full test coverage, code must be designed for testability. This ensures quality and enables future testing.

## Technology Constraints

### Language and Runtime

- **Python Version**: 3.13 or higher (REQUIRED)
- **Package Manager**: UV for all dependency management
- **Standard Library Only**: No third-party libraries (except development tools)
- **Platform Support**: MUST work on Windows WSL2, macOS, and Linux

### Storage and State

- **In-Memory Only**: No database, no file persistence in Phase I
- **Data Structures**: Python built-in types (list, dict, dataclass)
- **State Management**: Single source of truth in memory
- **Data Loss Acceptable**: Users understand data is lost on exit (Phase I limitation)

### Development Workflow

- **Claude Code Exclusive**: All code MUST be generated via Claude Code
- **Specification-Driven**: Every feature MUST have a specification document
- **No Manual Coding**: Developers do not manually write code (Claude Code generates it)
- **Version Control**: Git for tracking Claude Code-generated changes

## Code Quality Standards

### Naming Conventions

- **Functions and variables**: `snake_case`
- **Classes**: `PascalCase`
- **Constants**: `UPPER_SNAKE_CASE`
- **Private members**: Prefix with single underscore `_private_var`
- **Avoid abbreviations**: Use full descriptive names unless extremely common (e.g., `id`, `num`)

### File Organization

```text
src/
├── models/          # Data structures and storage
│   ├── __init__.py
│   └── task.py      # Task data class and in-memory store
├── services/        # Business logic
│   ├── __init__.py
│   └── task_service.py  # Task CRUD operations
├── cli/             # User interface
│   ├── __init__.py
│   ├── parser.py    # Command parsing
│   └── commands.py  # Command implementations
└── main.py          # Application entry point

tests/               # Future testing (Phase II+)
├── __init__.py
└── .gitkeep
```

### Code Quality Gates

- **No global variables**: Except for constants (all caps, typed with `Final`)
- **No magic numbers**: Extract to named constants
- **No dead code**: Remove unused imports, functions, variables
- **No code duplication**: Extract common logic into helper functions
- **Consistent formatting**: Follow PEP 8 style guide

## Performance Requirements

### Response Time

- **All operations**: < 100ms response time (perceived as instant)
- **Search operations**: < 50ms for up to 1000 tasks
- **Startup time**: < 500ms from command execution to prompt

### Scalability

- **Task capacity**: Support up to 1000 tasks in memory
- **Search efficiency**: Use appropriate data structures for fast lookup
- **Memory footprint**: < 50MB for typical usage (100 tasks)

### Optimization Guidelines

- Use appropriate data structures (dict for ID lookups, list for ordering)
- Avoid unnecessary iterations (prefer comprehensions over loops)
- Cache computed values when appropriate (e.g., task counts)
- Profile before optimizing (measure, don't guess)

## User Experience Principles

### Command Interface

- **Intuitive commands**: Clear, action-oriented verbs (add, list, complete, delete)
- **Consistent syntax**: `command [arguments] [flags]` pattern
- **Help accessibility**: `--help` flag on all commands
- **Graceful exit**: `exit` or `quit` command, Ctrl+C handling

### User Feedback

- **Immediate confirmation**: Every action shows success/failure message
- **Clear error messages**: Explain what went wrong and how to fix it
- **Progress indication**: For any operation taking >1 second
- **Visual clarity**: Use spacing, formatting to improve readability

### Examples

**Good Error Message**:
```
Error: Task ID '99' not found.
Available task IDs: 1, 2, 3, 5, 8
Use 'list' to see all tasks.
```

**Bad Error Message**:
```
KeyError: 99
```

### Prompts and Instructions

- **Clear prompts**: Indicate what input is expected
- **Examples provided**: Show command examples in help text
- **Confirmation for destructive actions**: Ask before deleting multiple tasks
- **Exit instructions**: Always visible or accessible via help

## Security & Data Integrity

### Input Sanitization

- **Type validation**: Ensure inputs match expected types
- **Range validation**: Check IDs exist, numbers are positive, strings are non-empty
- **Injection prevention**: No `eval()`, `exec()`, or unsafe string operations
- **Command parsing safety**: Use proper argument parsing (argparse or similar)

### Data Validation

- **Task ID validation**: Must be positive integer and exist in storage
- **Task description validation**: Non-empty, reasonable length (< 500 chars)
- **Status validation**: Only allow defined status values
- **Data consistency**: Validate state before and after operations

### Error Recovery

- **Graceful degradation**: Application continues running after errors
- **State preservation**: Errors should not corrupt in-memory data
- **User notification**: Clear communication when operations fail
- **No partial updates**: Operations should be atomic (all or nothing)

## Development Constraints

### Claude Code Workflow

1. **Specification First**: Write spec.md defining feature requirements
2. **Plan Design**: Generate plan.md with architecture and approach
3. **Task Breakdown**: Create tasks.md with granular implementation steps
4. **Implementation**: Claude Code generates code following specifications
5. **Validation**: Verify generated code meets requirements

### Specification Requirements

- Every feature MUST have a specification document before implementation
- Specifications MUST include user scenarios and acceptance criteria
- Specifications MUST define success metrics
- Changes to specifications MUST be documented and approved

### Code Generation Rules

- All code generated by Claude Code (no manual edits)
- Claude Code operates on specifications, not ad-hoc requests
- Generated code MUST follow all constitution principles
- Generated code MUST include type hints and docstrings

## Governance

### Constitution Authority

- This constitution supersedes all other development practices
- All code generated must comply with these principles
- Deviations require explicit justification and documentation
- Constitution violations found in review must be corrected

### Amendment Process

- Amendments require updating this document with rationale
- Version number incremented per semantic versioning:
  - **MAJOR**: Backward-incompatible principle changes (e.g., removing a NON-NEGOTIABLE rule)
  - **MINOR**: New principles added, significant expansions
  - **PATCH**: Clarifications, wording improvements, examples
- All dependent templates must be updated after amendments
- Team notification required for MAJOR and MINOR changes

### Compliance Review

- Every specification must reference applicable constitution principles
- Every plan must include "Constitution Check" section
- Code review verifies compliance with principles
- Non-compliance blocks merge until corrected

### Complexity Justification

- Any deviation from principles MUST be documented in plan.md
- "Complexity Tracking" table required for violations
- Must explain: what principle violated, why needed, why simpler approach rejected
- Complexity debt tracked and reviewed quarterly

### Versioning Policy

- Constitution uses semantic versioning (MAJOR.MINOR.PATCH)
- Each version has ratification date and last amended date
- Changes logged in sync impact report (HTML comment at top of file)
- Version history preserved in git

**Version**: 1.0.0 | **Ratified**: 2026-01-02 | **Last Amended**: 2026-01-02
