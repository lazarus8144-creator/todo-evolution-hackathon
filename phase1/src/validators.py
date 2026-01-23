"""Input validation functions.

This module provides pure functions for validating and sanitizing user inputs.

[Task: T-007, T-008, T-009, T-010] Validation functions
"""

from typing import Any
from src.models import ValidationError


def validate_title(title: str) -> str:
    """Validate and sanitize task title.

    Args:
        title: User-provided title string

    Returns:
        Sanitized title (trimmed, validated)

    Raises:
        ValidationError: If title is empty, whitespace-only, or exceeds 200 characters
    """
    sanitized = title.strip()

    if not sanitized:
        raise ValidationError(
            field="title", message="Title cannot be empty or whitespace-only"
        )

    if len(sanitized) > 200:
        raise ValidationError(
            field="title", message="Title cannot exceed 200 characters"
        )

    return sanitized


def validate_description(description: str) -> str:
    """Validate and sanitize task description.

    Args:
        description: User-provided description string

    Returns:
        Sanitized description (trimmed, truncated to 1000 chars if needed)
    """
    sanitized = description.strip()

    if len(sanitized) > 1000:
        print("Warning: Description truncated to 1000 characters")
        return sanitized[:1000]

    return sanitized


def validate_task_id(task_id: Any) -> int:
    """Validate task ID input.

    Args:
        task_id: User input (string, int, or other type)

    Returns:
        Validated integer task ID

    Raises:
        ValidationError: If input cannot be parsed as positive integer
    """
    try:
        id_int = int(task_id)
    except (ValueError, TypeError):
        raise ValidationError(
            field="task_id", message="Invalid task ID. Please enter a number."
        )

    if id_int < 1:
        raise ValidationError(
            field="task_id", message="Task ID must be a positive integer"
        )

    return id_int


def sanitize_input(text: str) -> str:
    """Sanitize user input by trimming whitespace.

    Args:
        text: Raw user input

    Returns:
        Trimmed string with leading/trailing whitespace removed
    """
    return text.strip()
