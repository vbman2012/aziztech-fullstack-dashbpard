"""
Pydantic schemas for request/response validation.
Follows Interface Segregation Principle - specific schemas for each use case.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

# ============================================================================
# Permission Schemas
# ============================================================================


class PermissionBase(BaseModel):
    """Base permission schema with common fields."""

    name: str = Field(..., min_length=3, max_length=100, description="Permission name")
    description: str | None = Field(None, max_length=255)
    resource: str = Field(..., min_length=2, max_length=50)
    action: str = Field(..., min_length=2, max_length=50)


class PermissionCreate(PermissionBase):
    """Schema for creating a new permission."""

    pass


class PermissionUpdate(BaseModel):
    """Schema for updating a permission."""

    description: str | None = Field(None, max_length=255)


class PermissionResponse(PermissionBase):
    """Schema for permission in responses."""

    id: int

    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# Role Schemas
# ============================================================================


class RoleBase(BaseModel):
    """Base role schema with common fields."""

    name: str = Field(..., min_length=2, max_length=50, description="Role name")
    description: str | None = Field(None, max_length=255)
    is_default: bool = Field(default=False, description="Assign to new users")


class RoleCreate(RoleBase):
    """Schema for creating a new role."""

    permission_ids: list[int] = Field(default_factory=list, description="Permission IDs")


class RoleUpdate(BaseModel):
    """Schema for updating a role."""

    name: str | None = Field(None, min_length=2, max_length=50)
    description: str | None = Field(None, max_length=255)
    is_default: bool | None = None
    permission_ids: list[int] | None = None


class RoleResponse(RoleBase):
    """Schema for role in responses."""

    id: int
    permissions: list[PermissionResponse] = []

    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# User Schemas
# ============================================================================


class UserBase(BaseModel):
    """Base user schema with common fields."""

    email: EmailStr = Field(..., description="User email address")
    username: str = Field(..., min_length=3, max_length=50, description="Unique username")
    full_name: str | None = Field(None, max_length=255)


class UserCreate(UserBase):
    """Schema for user registration."""

    password: str = Field(
        ..., min_length=8, max_length=100, description="User password (min 8 characters)"
    )
    role_ids: list[int] = Field(default_factory=list, description="Role IDs to assign (optional)")


class UserUpdate(BaseModel):
    """Schema for updating user information."""

    email: EmailStr | None = None
    username: str | None = Field(None, min_length=3, max_length=50)
    full_name: str | None = Field(None, max_length=255)
    password: str | None = Field(None, min_length=8, max_length=100)
    is_active: bool | None = None
    role_ids: list[int] | None = None


class UserUpdateMe(BaseModel):
    """Schema for users updating their own profile."""

    email: EmailStr | None = None
    full_name: str | None = Field(None, max_length=255)
    password: str | None = Field(None, min_length=8, max_length=100)


class UserResponse(UserBase):
    """Schema for user in responses."""

    id: int
    is_active: bool
    is_superuser: bool
    totp_enabled: bool = False
    created_at: datetime
    updated_at: datetime
    roles: list[RoleResponse] = []

    model_config = ConfigDict(from_attributes=True)


class UserWithPermissions(UserResponse):
    """Extended user response with permissions."""

    permissions: list[str] = Field(default_factory=list)

    @classmethod
    def from_user(cls, user, permissions: list[str]):
        """Create from User model with permissions."""
        data = {**UserResponse.model_validate(user).model_dump(), "permissions": permissions}
        return cls(**data)


# ============================================================================
# Authentication Schemas
# ============================================================================


class Token(BaseModel):
    """JWT token response schema."""

    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")


class TokenPayload(BaseModel):
    """JWT token payload schema."""

    sub: str = Field(..., description="Subject (user ID)")
    exp: datetime = Field(..., description="Expiration time")
    type: str = Field(..., description="Token type (access/refresh)")


class LoginRequest(BaseModel):
    """Login request schema."""

    username: str = Field(..., description="Username or email")
    password: str = Field(..., description="User password")


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""

    refresh_token: str = Field(..., description="Valid refresh token")


class LogoutRequest(BaseModel):
    """Logout request schema."""

    refresh_token: str | None = Field(None, description="Refresh token to blacklist")


class PasswordChangeRequest(BaseModel):
    """Password change request schema."""

    current_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, max_length=100, description="New password (min 8 characters)")


# ============================================================================
# Pagination and Filters
# ============================================================================


class PaginationParams(BaseModel):
    """Pagination parameters."""

    skip: int = Field(default=0, ge=0, description="Number of records to skip")
    limit: int = Field(default=100, ge=1, le=1000, description="Max records to return")


class UserListResponse(BaseModel):
    """Paginated user list response."""

    items: list[UserResponse]
    total: int
    skip: int
    limit: int


# ============================================================================
# Message Schemas
# ============================================================================


class Message(BaseModel):
    """Generic message response."""

    message: str = Field(..., description="Response message")
