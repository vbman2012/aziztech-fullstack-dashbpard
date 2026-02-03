"""
Security utilities for authentication and authorization.
Follows Single Responsibility Principle - handles only security operations.
"""

from datetime import datetime, timedelta
from typing import Any
import uuid

import bcrypt
from jose import JWTError, jwt

from app.core.config import settings


def generate_jti() -> str:
    """Generate a unique JWT ID."""
    return uuid.uuid4().hex


class PasswordHandler:
    """Handles password hashing and verification using bcrypt directly."""

    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash a plain text password using bcrypt.

        Args:
            password: Plain text password

        Returns:
            Hashed password string
        """
        # Bcrypt requires bytes
        password_bytes = password.encode("utf-8")
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode("utf-8")

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """
        Verify a password against its hash.

        Args:
            plain_password: Plain text password to verify
            hashed_password: Hashed password to check against

        Returns:
            True if password matches, False otherwise
        """
        password_bytes = plain_password.encode("utf-8")
        hashed_bytes = hashed_password.encode("utf-8")
        return bcrypt.checkpw(password_bytes, hashed_bytes)


class JWTHandler:
    """Handles JWT token creation and validation."""

    @staticmethod
    def create_access_token(
        subject: str | int,
        expires_delta: timedelta | None = None,
        additional_claims: dict[str, Any] | None = None,
    ) -> tuple[str, str, datetime]:
        """
        Create a JWT access token.

        Args:
            subject: Subject of the token (usually user ID)
            expires_delta: Token expiration time delta
            additional_claims: Additional claims to include

        Returns:
            Tuple of (encoded JWT token, JTI, expiration datetime)
        """
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

        jti = generate_jti()
        to_encode = {
            "exp": expire,
            "sub": str(subject),
            "type": "access",
            "jti": jti,
            "iat": datetime.utcnow()
        }

        if additional_claims:
            to_encode.update(additional_claims)

        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt, jti, expire

    @staticmethod
    def create_refresh_token(subject: str | int) -> tuple[str, str, datetime]:
        """
        Create a JWT refresh token.

        Args:
            subject: Subject of the token (usually user ID)

        Returns:
            Tuple of (encoded JWT refresh token, JTI, expiration datetime)
        """
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        jti = generate_jti()

        to_encode = {
            "exp": expire,
            "sub": str(subject),
            "type": "refresh",
            "jti": jti,
            "iat": datetime.utcnow()
        }

        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt, jti, expire

    @staticmethod
    def decode_token(token: str) -> dict[str, Any]:
        """
        Decode and validate a JWT token.

        Args:
            token: JWT token string

        Returns:
            Decoded token payload

        Raises:
            JWTError: If token is invalid or expired
        """
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            return payload
        except JWTError as e:
            raise e


# Convenience functions
def hash_password(password: str) -> str:
    """Hash a password."""
    return PasswordHandler.hash_password(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password."""
    return PasswordHandler.verify_password(plain_password, hashed_password)


def create_access_token(subject: str | int, **kwargs) -> tuple[str, str, datetime]:
    """Create an access token. Returns (token, jti, expires_at)."""
    return JWTHandler.create_access_token(subject, **kwargs)


def create_refresh_token(subject: str | int) -> tuple[str, str, datetime]:
    """Create a refresh token. Returns (token, jti, expires_at)."""
    return JWTHandler.create_refresh_token(subject)


def decode_token(token: str) -> dict[str, Any]:
    """Decode a JWT token."""
    return JWTHandler.decode_token(token)
