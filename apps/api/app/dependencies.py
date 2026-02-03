"""
Dependency injection functions for FastAPI.
Follows Dependency Inversion Principle.
"""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.db.database import get_db
from app.models.user import User
from app.services.user_service import UserService
from app.services.token_service import TokenService

# Security scheme
security = HTTPBearer()


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """
    Get UserService instance.

    Args:
        db: Database session

    Returns:
        UserService instance
    """
    return UserService(db)


def get_token_service(db: Session = Depends(get_db)) -> TokenService:
    """
    Get TokenService instance.

    Args:
        db: Database session

    Returns:
        TokenService instance
    """
    return TokenService(db)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    user_service: UserService = Depends(get_user_service),
    token_service: TokenService = Depends(get_token_service),
) -> User:
    """
    Get current authenticated user from JWT token.

    Args:
        credentials: HTTP authorization credentials
        user_service: User service instance
        token_service: Token service instance

    Returns:
        Current user instance

    Raises:
        HTTPException: If token is invalid or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        token = credentials.credentials
        payload = decode_token(token)

        # Verify token type
        if payload.get("type") != "access":
            raise credentials_exception

        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception

        # Check if token is blacklisted
        jti = payload.get("jti")
        if jti and token_service.is_blacklisted(jti):
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = user_service.get_by_id(int(user_id))
    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")

    return user


async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Get current active user (alias for get_current_user)."""
    return current_user


async def get_current_superuser(current_user: User = Depends(get_current_user)) -> User:
    """
    Verify current user is a superuser.

    Args:
        current_user: Current authenticated user

    Returns:
        Current user if superuser

    Raises:
        HTTPException: If user is not a superuser
    """
    if not current_user.is_superuser:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough privileges")
    return current_user


class PermissionChecker:
    """
    Dependency class for checking user permissions.

    Example:
        @router.get("/users", dependencies=[Depends(PermissionChecker("users:read"))])
        def get_users():
            ...
    """

    def __init__(self, permission: str):
        """
        Initialize permission checker.

        Args:
            permission: Required permission name (e.g., "users:read")
        """
        self.permission = permission

    async def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        """
        Check if current user has required permission.

        Args:
            current_user: Current authenticated user

        Returns:
            Current user if has permission

        Raises:
            HTTPException: If user doesn't have permission
        """
        if not current_user.has_permission(self.permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {self.permission} required",
            )
        return current_user


class RoleChecker:
    """
    Dependency class for checking user roles.

    Example:
        @router.get("/admin", dependencies=[Depends(RoleChecker("admin"))])
        def admin_panel():
            ...
    """

    def __init__(self, role: str):
        """
        Initialize role checker.

        Args:
            role: Required role name
        """
        self.role = role

    async def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        """
        Check if current user has required role.

        Args:
            current_user: Current authenticated user

        Returns:
            Current user if has role

        Raises:
            HTTPException: If user doesn't have role
        """
        if not current_user.has_role(self.role) and not current_user.is_superuser:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail=f"Role required: {self.role}"
            )
        return current_user


# Type aliases for cleaner code
CurrentUser = Annotated[User, Depends(get_current_user)]
CurrentActiveUser = Annotated[User, Depends(get_current_active_user)]
CurrentSuperuser = Annotated[User, Depends(get_current_superuser)]
