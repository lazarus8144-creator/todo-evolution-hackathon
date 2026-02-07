"""
SP-T011: Domain exceptions for service layer

Custom exceptions that represent business logic failures.
These are caught by FastAPI exception handlers (T014) and mapped to HTTP responses.
"""


class TaskNotFoundError(Exception):
    """
    Raised when a task does not exist or does not belong to the authenticated user.

    Maps to HTTP 404 Not Found.
    Used for both non-existent tasks and tasks owned by other users (security through obscurity).
    """

    def __init__(self, task_id: int):
        self.task_id = task_id
        super().__init__(f"Task {task_id} not found")


class ForbiddenError(Exception):
    """
    Raised when a user attempts to access/modify a resource they don't own.

    Maps to HTTP 403 Forbidden.
    Used when we want to explicitly communicate ownership violation
    (vs TaskNotFoundError which hides whether the task exists).
    """

    def __init__(self, message: str = "You do not have permission to access this resource"):
        self.message = message
        super().__init__(message)


class UnauthorizedError(Exception):
    """
    Raised when JWT authentication fails or is missing.

    Maps to HTTP 401 Unauthorized.
    Used for missing tokens, invalid signatures, expired tokens, etc.
    """

    def __init__(self, message: str = "Valid authentication token required"):
        self.message = message
        super().__init__(message)


class ValidationError(Exception):
    """
    Raised when business validation rules are violated.

    Maps to HTTP 400 Bad Request or 422 Unprocessable Entity.
    Used for domain-level validation failures (e.g., title too long, description too long).
    """

    def __init__(self, message: str, details: dict[str, str] | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(message)
