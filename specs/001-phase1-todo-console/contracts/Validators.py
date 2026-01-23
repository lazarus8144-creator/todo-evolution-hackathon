"""Validators Interface Contract

This file defines the public interface for the Validators module.

Component: Validators
Layer: Business Logic (Layer 2)
Responsibilities:
    - Validate and sanitize user inputs
    - Enforce business rules (title length, description length, etc.)
    - Raise structured ValidationError with helpful messages
    - Provide pure functions (no side effects, no state)

Dependencies: ValidationError (from models)

Design Pattern: Pure functions module (no class, no state)
"""

from typing import Any

from models import ValidationError


# === Validation Functions ===

def validate_title(title: str) -> str:
    """Validate and sanitize task title.

    Validation Rules:
        - Must be non-empty after trimming whitespace
        - Cannot be whitespace-only
        - Maximum 200 characters after trimming
        - Minimum 1 character after trimming

    Sanitization:
        - Strip leading/trailing whitespace

    Args:
        title: User-provided title string (raw input)

    Returns:
        Sanitized title (trimmed, validated)

    Raises:
        ValidationError: If title is empty, whitespace-only, or exceeds 200 characters
            - field="title"
            - message describes the specific validation failure

    Examples:
        >>> validate_title("  Buy milk  ")
        "Buy milk"

        >>> validate_title("")
        Raises ValidationError(field="title", message="Title cannot be empty or whitespace-only")

        >>> validate_title("   ")
        Raises ValidationError(field="title", message="Title cannot be empty or whitespace-only")

        >>> validate_title("A" * 201)
        Raises ValidationError(field="title", message="Title cannot exceed 200 characters")

    Time Complexity: O(n) where n = length of title (for strip and len)
    Space Complexity: O(n) (creates trimmed string)
    """
    sanitized = title.strip()

    if not sanitized:
        raise ValidationError(
            field="title",
            message="Title cannot be empty or whitespace-only"
        )

    if len(sanitized) > 200:
        raise ValidationError(
            field="title",
            message="Title cannot exceed 200 characters"
        )

    return sanitized


def validate_description(description: str) -> str:
    """Validate and sanitize task description.

    Validation Rules:
        - Maximum 1000 characters after trimming
        - Empty description is allowed (optional field)

    Sanitization:
        - Strip leading/trailing whitespace
        - Truncate to 1000 characters if exceeded (with warning)

    Args:
        description: User-provided description string (raw input, optional)

    Returns:
        Sanitized description (trimmed, truncated to 1000 chars if needed)

    Raises:
        None (descriptions are optional, truncation handled gracefully)

    Side Effects:
        Prints warning to stdout if description is truncated

    Examples:
        >>> validate_description("  At the store  ")
        "At the store"

        >>> validate_description("")
        ""

        >>> validate_description("A" * 1500)
        (prints warning, returns first 1000 characters)
        "AAA...AAA" (1000 A's)

    Time Complexity: O(n) where n = length of description
    Space Complexity: O(n) (creates trimmed/truncated string)
    """
    sanitized = description.strip()

    if len(sanitized) > 1000:
        print("Warning: Description truncated to 1000 characters")
        return sanitized[:1000]

    return sanitized


def validate_task_id(task_id: Any) -> int:
    """Validate task ID input.

    Validation Rules:
        - Must be convertible to integer
        - Must be positive (>= 1)

    Args:
        task_id: User input (string, int, or other type)

    Returns:
        Validated integer task ID (>= 1)

    Raises:
        ValidationError: If input cannot be parsed as positive integer
            - field="task_id"
            - message describes the specific validation failure

    Examples:
        >>> validate_task_id("5")
        5

        >>> validate_task_id(10)
        10

        >>> validate_task_id("abc")
        Raises ValidationError(field="task_id", message="Invalid task ID. Please enter a number.")

        >>> validate_task_id(0)
        Raises ValidationError(field="task_id", message="Task ID must be a positive integer")

        >>> validate_task_id(-5)
        Raises ValidationError(field="task_id", message="Task ID must be a positive integer")

    Time Complexity: O(1)
    Space Complexity: O(1)
    """
    try:
        id_int = int(task_id)
    except (ValueError, TypeError):
        raise ValidationError(
            field="task_id",
            message="Invalid task ID. Please enter a number."
        )

    if id_int < 1:
        raise ValidationError(
            field="task_id",
            message="Task ID must be a positive integer"
        )

    return id_int


def sanitize_input(text: str) -> str:
    """Sanitize user input by trimming whitespace.

    This is a general-purpose sanitization function used by other validators.

    Args:
        text: Raw user input

    Returns:
        Trimmed string with leading/trailing whitespace removed

    Raises:
        None (never raises exceptions)

    Example:
        >>> sanitize_input("  hello  ")
        "hello"

        >>> sanitize_input("")
        ""

    Time Complexity: O(n) where n = length of text
    Space Complexity: O(n) (creates new string)
    """
    return text.strip()


# === Validation Constants ===

TITLE_MIN_LENGTH: int = 1
TITLE_MAX_LENGTH: int = 200
DESCRIPTION_MAX_LENGTH: int = 1000
TASK_ID_MIN_VALUE: int = 1


# === Type Checking Helpers ===

def _example_usage() -> None:
    """Example usage demonstrating all validation functions.

    This function is for documentation purposes only (not called at runtime).
    """
    # Valid title
    title = validate_title("Buy groceries")
    assert title == "Buy groceries"

    # Valid description
    description = validate_description("At Whole Foods on Main Street")
    assert description == "At Whole Foods on Main Street"

    # Valid task ID
    task_id = validate_task_id("42")
    assert task_id == 42

    # Error handling
    try:
        validate_title("")
    except ValidationError as e:
        print(f"Validation failed: {e.message}")
        # Output: "Validation failed: Title cannot be empty or whitespace-only"
