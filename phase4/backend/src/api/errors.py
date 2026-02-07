"""
SP-T014: FastAPI exception handlers

Maps domain exceptions to HTTP responses with consistent error format.
Implements constitutional principle VII (Structured Error Handling).

All error responses follow this format:
{
    "error": {
        "code": "ERROR_CODE",
        "message": "Human-readable message",
        "details": {}  # Optional additional context
    }
}
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError as PydanticValidationError

from src.services.exceptions import (
    TaskNotFoundError,
    ForbiddenError,
    UnauthorizedError,
    ValidationError,
)


def create_error_response(code: str, message: str, details: dict | None = None) -> dict:
    """
    Create a consistent error response structure.

    Args:
        code: Machine-readable error code
        message: Human-readable error message
        details: Optional additional error details

    Returns:
        dict: Structured error response
    """
    error_body = {
        "error": {
            "code": code,
            "message": message,
        }
    }

    if details:
        error_body["error"]["details"] = details

    return error_body


def register_exception_handlers(app: FastAPI) -> None:
    """
    Register all exception handlers with the FastAPI application.

    This function should be called during app initialization (main.py).

    Args:
        app: FastAPI application instance
    """

    @app.exception_handler(TaskNotFoundError)
    async def task_not_found_handler(request: Request, exc: TaskNotFoundError) -> JSONResponse:
        """
        Handle TaskNotFoundError -> HTTP 404 Not Found

        Used when a task doesn't exist or doesn't belong to the user.
        For security, we don't distinguish between non-existent and not-owned tasks.
        """
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=create_error_response(
                code="TASK_NOT_FOUND",
                message="Task not found",
            ),
        )

    @app.exception_handler(ForbiddenError)
    async def forbidden_handler(request: Request, exc: ForbiddenError) -> JSONResponse:
        """
        Handle ForbiddenError -> HTTP 403 Forbidden

        Used when a user attempts to access/modify a resource they don't own.
        """
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content=create_error_response(
                code="FORBIDDEN",
                message=exc.message,
            ),
        )

    @app.exception_handler(UnauthorizedError)
    async def unauthorized_handler(request: Request, exc: UnauthorizedError) -> JSONResponse:
        """
        Handle UnauthorizedError -> HTTP 401 Unauthorized

        Used when JWT authentication fails (missing, invalid, expired token).
        """
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content=create_error_response(
                code="UNAUTHORIZED",
                message=exc.message,
            ),
            headers={"WWW-Authenticate": "Bearer"},
        )

    @app.exception_handler(ValidationError)
    async def validation_error_handler(request: Request, exc: ValidationError) -> JSONResponse:
        """
        Handle ValidationError -> HTTP 400 Bad Request

        Used for business validation failures (e.g., title too long).
        """
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=create_error_response(
                code="VALIDATION_ERROR",
                message=exc.message,
                details=exc.details if exc.details else None,
            ),
        )

    @app.exception_handler(PydanticValidationError)
    async def pydantic_validation_handler(
        request: Request, exc: PydanticValidationError
    ) -> JSONResponse:
        """
        Handle Pydantic ValidationError -> HTTP 422 Unprocessable Entity

        Used for request schema validation failures (FastAPI automatic validation).
        """
        # Format Pydantic validation errors for consistent response
        details = {}
        for error in exc.errors():
            field = ".".join(str(loc) for loc in error["loc"])
            details[field] = error["msg"]

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=create_error_response(
                code="VALIDATION_ERROR",
                message="Request validation failed",
                details=details,
            ),
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        """
        Handle unexpected exceptions -> HTTP 500 Internal Server Error

        Catches all unhandled exceptions to ensure consistent error response format.
        Does NOT expose sensitive information (stack traces, database details) in production.
        """
        # Log the full exception for debugging (implementation in T093-T094)
        import logging

        logging.error(f"Unhandled exception: {exc}", exc_info=True)

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=create_error_response(
                code="INTERNAL_SERVER_ERROR",
                message="An unexpected error occurred",
            ),
        )
