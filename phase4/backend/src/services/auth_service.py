"""
Auth Service - User authentication business logic

Handles user registration (signup) and authentication (login).
Follows the same patterns as task_service.py for consistency.
"""

from datetime import datetime, timedelta
from typing import Optional

import bcrypt
from jose import jwt
from sqlmodel import Session, select
from email_validator import validate_email, EmailNotValidError

from src.config import settings
from src.models.database import User
from src.services.exceptions import UnauthorizedError, ValidationError


class AuthService:
    """
    Authentication service with static methods for signup and login.

    Handles:
    - User registration with email validation and password hashing
    - User authentication with password verification
    - JWT token generation
    """

    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash a password using bcrypt.

        Args:
            password: Plain text password

        Returns:
            Bcrypt hashed password string
        """
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """
        Verify a password against its hash.

        Args:
            password: Plain text password to verify
            password_hash: Bcrypt hash to compare against

        Returns:
            True if password matches, False otherwise
        """
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))

    @staticmethod
    def create_access_token(user_id: str, expires_delta: Optional[timedelta] = None) -> str:
        """
        Create a JWT access token for a user.

        Args:
            user_id: User's UUID to encode in token
            expires_delta: Optional custom expiration time

        Returns:
            JWT token string
        """
        if expires_delta is None:
            expires_delta = timedelta(minutes=settings.jwt_expiration_minutes)

        expire = datetime.utcnow() + expires_delta

        to_encode = {
            "sub": user_id,  # Subject claim (user ID)
            "exp": expire,  # Expiration claim
            "iat": datetime.utcnow(),  # Issued at claim
            "type": "access",  # Token type
        }

        encoded_jwt = jwt.encode(
            to_encode,
            settings.jwt_secret,
            algorithm=settings.jwt_algorithm,
        )

        return encoded_jwt

    @staticmethod
    def validate_email_format(email: str) -> str:
        """
        Validate and normalize email address.

        Args:
            email: Email address to validate

        Returns:
            Normalized email address

        Raises:
            ValidationError: If email format is invalid
        """
        try:
            validation = validate_email(email, check_deliverability=False)
            return validation.normalized
        except EmailNotValidError as e:
            raise ValidationError(f"Invalid email format: {str(e)}")

    @staticmethod
    def signup(
        db: Session,
        email: str,
        password: str,
        name: Optional[str] = None,
    ) -> tuple[User, str]:
        """
        Register a new user.

        Args:
            db: Database session
            email: User email address
            password: User password (plain text)
            name: Optional display name

        Returns:
            Tuple of (created User object, JWT access token)

        Raises:
            ValidationError: If email is invalid or already exists
        """
        # Validate email format
        normalized_email = AuthService.validate_email_format(email)

        # Check if email already exists
        existing_user = db.exec(
            select(User).where(User.email == normalized_email)
        ).first()

        if existing_user:
            raise ValidationError("An account with this email already exists")

        # Validate password strength
        if len(password) < 8:
            raise ValidationError("Password must be at least 8 characters long")

        # Hash password
        password_hash = AuthService.hash_password(password)

        # Create user
        user = User(
            email=normalized_email,
            password_hash=password_hash,
            name=name,
            is_active=True,
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        # Generate access token
        access_token = AuthService.create_access_token(user.id)

        return user, access_token

    @staticmethod
    def login(
        db: Session,
        email: str,
        password: str,
    ) -> tuple[User, str]:
        """
        Authenticate a user.

        Args:
            db: Database session
            email: User email address
            password: User password (plain text)

        Returns:
            Tuple of (authenticated User object, JWT access token)

        Raises:
            UnauthorizedError: If credentials are invalid
        """
        # Normalize email for lookup
        try:
            normalized_email = AuthService.validate_email_format(email)
        except ValidationError:
            # Don't reveal if email format is wrong vs not found
            raise UnauthorizedError("Invalid email or password")

        # Find user by email
        user = db.exec(select(User).where(User.email == normalized_email)).first()

        if not user:
            # Don't reveal if email exists or not (security best practice)
            raise UnauthorizedError("Invalid email or password")

        # Verify password
        if not AuthService.verify_password(password, user.password_hash):
            raise UnauthorizedError("Invalid email or password")

        # Check if account is active
        if not user.is_active:
            raise UnauthorizedError("Account is disabled")

        # Generate access token
        access_token = AuthService.create_access_token(user.id)

        return user, access_token

    @staticmethod
    def get_user_by_id(db: Session, user_id: str) -> Optional[User]:
        """
        Get a user by their ID.

        Args:
            db: Database session
            user_id: User UUID

        Returns:
            User object or None if not found
        """
        return db.exec(select(User).where(User.id == user_id)).first()
