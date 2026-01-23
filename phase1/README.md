# Todo Console App - Phase I

A command-line todo management application with in-memory storage.

## Features

- ✅ Add tasks with titles and descriptions
- ✅ View all tasks in a formatted table
- ✅ Mark tasks as complete/incomplete (✓/✗ icons)
- ✅ Update task titles and descriptions
- ✅ Delete tasks with confirmation
- ✅ Numbered menu interface (1-6)
- ✅ Comprehensive error handling
- ✅ Input validation
- ✅ Graceful exit (Ctrl+C or Exit option)

## Installation

```bash
# Install with UV (optional, no dependencies needed)
uv sync

# Or just ensure Python 3.13+ is installed
python3 --version  # Should be 3.13.0 or higher
```

## Usage

Run the application from the phase1 directory:

```bash
# Method 1: Using Python module syntax (recommended)
python3 -m src.main

# Method 2: Using UV
uv run python -m src.main
```

Follow the numbered menu (1-6) to manage your tasks:
1. Add Task
2. View Tasks
3. Update Task
4. Mark Complete/Incomplete
5. Delete Task
6. Exit

## Requirements

- Python 3.13+
- Standard library only (no external dependencies)
- UTF-8 compatible terminal

## Phase I Limitations

⚠️ **Data is not persistent**:
- In-memory storage only (data lost on exit)
- No file-based or database storage
- Single-user, single-session operation

## Examples

```bash
# Add a task
Select an option (1-6): 1
Enter task title: Buy groceries
Enter task description (optional): Milk, eggs, bread

# View all tasks
Select an option (1-6): 2
# Shows formatted table with ID, Status, Title, Description

# Mark task #1 as complete
Select an option (1-6): 4
Enter task ID to toggle: 1

# Update task #1
Select an option (1-6): 3
Enter task ID to update: 1
New title (press Enter to keep current): Buy groceries at Whole Foods

# Delete task #1
Select an option (1-6): 5
Enter task ID to delete: 1
Delete task #1 'Buy groceries at Whole Foods'? (y/n): y
```

## Architecture

Built following clean architecture principles:
- **Layer 1 (Presentation)**: `cli.py`, `display.py`, `main.py`
- **Layer 2 (Business Logic)**: `todo_manager.py`, `validators.py`
- **Layer 3 (Data)**: `models.py`, `storage.py`

See `specs/001-todo-console-app/` for detailed specification and design documents.

## Development

This project was developed using Spec-Driven Development (SDD):
- Constitution: `.specify/memory/constitution.md`
- Specification: `specs/001-todo-console-app/spec.md`
- Implementation Plan: `specs/001-phase1-todo-console/plan.md`
- Tasks: `specs/001-phase1-todo-console/tasks.md`

All code generated following constitutional principles:
- Python 3.13+ type hints
- Functions under 20 lines
- Immutable data structures (frozen dataclass)
- Comprehensive error handling
- No external dependencies
