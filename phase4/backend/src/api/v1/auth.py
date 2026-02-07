"""
Auth API Routes - User authentication endpoints

Provides signup and login endpoints following the same patterns as tasks.py.
"""

from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from src.api.dependencies import get_db
from src.models.schemas import (
    SignupRequest,
    LoginRequest,
    AuthResponse,
    UserResponse,
)
from src.services.auth_service import AuthService

# Create router with prefix and tags for OpenAPI docs
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/signup",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account with email and password. Returns JWT access token.",
    responses={
        201: {"description": "User created successfully"},
        400: {"description": "Validation error (invalid email, password too short, email exists)"},
        422: {"description": "Request validation failed"},
    },
)
def signup(
    request: SignupRequest,
    db: Session = Depends(get_db),
) -> AuthResponse:
    """
    Register a new user account.

    - Validates email format
    - Checks for duplicate email
    - Hashes password with bcrypt
    - Creates user in database
    - Returns JWT access token for immediate login
    """
    user, access_token = AuthService.signup(
        db=db,
        email=request.email,
        password=request.password,
        name=request.name,
    )

    return AuthResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/login",
    response_model=AuthResponse,
    status_code=status.HTTP_200_OK,
    summary="Authenticate user",
    description="Authenticate with email and password. Returns JWT access token.",
    responses={
        200: {"description": "Login successful"},
        401: {"description": "Invalid credentials"},
        422: {"description": "Request validation failed"},
    },
)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
) -> AuthResponse:
    """
    Authenticate a user and return access token.

    - Validates credentials against database
    - Verifies password hash
    - Returns JWT access token on success
    - Generic error message on failure (security best practice)
    """
    user, access_token = AuthService.login(
        db=db,
        email=request.email,
        password=request.password,
    )

    return AuthResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )
