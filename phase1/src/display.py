"""Display formatting for console output.

This module provides pure functions for formatting task data for display.

[Task: T-022, T-023, T-024] Display formatting
"""

from src.models import Task


def format_status(completed: bool) -> str:
    """Format completion status as icon.

    Args:
        completed: Task completion status

    Returns:
        Status icon (✓ for complete, ✗ for incomplete)
    """
    return "✓" if completed else "✗"


def format_task(task: Task) -> str:
    """Format a single task for display.

    Args:
        task: Task object to format

    Returns:
        Formatted string with task details
    """
    status = format_status(task.completed)
    desc = f" - {task.description}" if task.description else ""
    return f"[{task.id}] {status} {task.title}{desc}"


def format_task_list(tasks: list[Task]) -> str:
    """Format task list as table.

    Args:
        tasks: List of Task objects

    Returns:
        Formatted table string with all tasks
    """
    if not tasks:
        return "No tasks yet. Add your first task to get started!"

    lines = [
        "=" * 70,
        f"{'ID':<5} {'Status':<8} {'Title':<25} {'Description':<30}",
        "=" * 70,
    ]

    for task in tasks:
        status = format_status(task.completed)
        title = task.title[:25]
        desc = task.description[:30] if task.description else ""
        lines.append(f"{task.id:<5} {status:<8} {title:<25} {desc:<30}")

    lines.append("=" * 70)
    lines.append(f"Total tasks: {len(tasks)}")
    return "\n".join(lines)
