"""
SP-T012 & SP-T013: FastAPI dependencies for database sessions and JWT authentication

Provides dependency injection for:
- Database sessions (get_db) - manages session lifecycle per request
- JWT authentication (get_current_user) - validates tokens and extracts user_id
"""

from typing import Generator
from fastapi import Depends, Header
from jose import JWTError, jwt
from sqlmodel import Session

from src.config import settings
from src.database.connection import get_session
from src.services.exceptions import UnauthorizedError


# SP-T012: Database session dependency
def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides a database session for each request.

    The session is automatically:
    - Created at the start of the request
    - Committed if the request succeeds
    - Rolled back if an exception occurs
    - Closed when the request completes

    Yields:
        Session: SQLModel database session

    Example:
        @app.get("/tasks")
        def list_tasks(db: Session = Depends(get_db)):
            return db.query(Task).all()
    """
    db = get_session()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


# SP-T013: JWT authentication dependency
def get_current_user(authorization: str = Header(..., alias="Authorization")) -> str:
    """
    FastAPI dependency that validates JWT tokens and extracts user_id.

    Enforces JWT authentication on all endpoints where used.
    Validates token signature, expiration, and extracts user_id claim.

    Args:
        authorization: Authorization header value (format: "Bearer <token>")

    Returns:
        str: Authenticated user's user_id extracted from JWT claims

    Raises:
        UnauthorizedError: If token is missing, invalid, expired, or malformed

    Example:
        @app.post("/tasks")
        def create_task(
            task_data: TaskCreateRequest,
            user_id: str = Depends(get_current_user),
            db: Session = Depends(get_db)
        ):
            return task_service.create_task(db, user_id, task_data)
    """
    # Check Authorization header format
    if not authorization.startswith("Bearer "):
        raise UnauthorizedError("Invalid authorization header format. Expected: Bearer <token>")

    # Extract token from "Bearer <token>"
    token = authorization.replace("Bearer ", "").strip()

    if not token:
        raise UnauthorizedError("Missing authentication token")

    try:
        # Validate JWT signature and decode payload
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )

        # Extract user_id from JWT claims
        # Better Auth typically uses "sub" (subject) claim for user_id
        user_id: str | None = payload.get("sub") or payload.get("user_id")

        if not user_id:
            raise UnauthorizedError("Invalid token: missing user identifier")

        return user_id

    except JWTError as e:
        # JWT validation failed (invalid signature, expired, malformed, etc.)
        raise UnauthorizedError(f"Invalid or expired authentication token: {str(e)}")
