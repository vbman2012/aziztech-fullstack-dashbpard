"""
Users router with CRUD operations and role-based permissions.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.dependencies import (
    CurrentUser,
    CurrentSuperuser,
    PermissionChecker,
    get_user_service
)
from app.services.user_service import UserService
from app.schemas.user import (
    UserResponse,
    UserCreate,
    UserUpdate,
    UserUpdateMe,
    UserListResponse,
    UserWithPermissions,
    Message
)


router = APIRouter(prefix="/users", tags=["users"])


@router.get(
    "",
    response_model=UserListResponse,
    dependencies=[Depends(PermissionChecker("users:read"))]
)
def get_users(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=1000),
    user_service: UserService = Depends(get_user_service),
    current_user: CurrentUser = None
):
    """
    Get list of users with pagination.
    
    Requires permission: **users:read**
    
    - **skip**: Number of records to skip (default: 0)
    - **limit**: Maximum number of records to return (default: 100, max: 1000)
    """
    users, total = user_service.get_multi(skip=skip, limit=limit)
    
    return UserListResponse(
        items=users,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get(
    "/me",
    response_model=UserWithPermissions
)
def get_current_user_profile(current_user: CurrentUser):
    """
    Get current user's profile with permissions.
    
    Returns user information along with all assigned permissions.
    """
    permissions = current_user.get_all_permissions()
    return UserWithPermissions.from_user(current_user, permissions)


@router.patch(
    "/me",
    response_model=UserResponse
)
def update_current_user_profile(
    user_update: UserUpdateMe,
    current_user: CurrentUser,
    user_service: UserService = Depends(get_user_service)
):
    """
    Update current user's own profile.
    
    Users can update their own:
    - Email
    - Full name
    - Password
    """
    # Convert to UserUpdate with only allowed fields
    update_data = user_update.model_dump(exclude_unset=True)
    full_update = UserUpdate(**update_data)
    
    updated_user = user_service.update(current_user.id, full_update)
    return updated_user


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(PermissionChecker("users:read"))]
)
def get_user_by_id(
    user_id: int,
    user_service: UserService = Depends(get_user_service)
):
    """
    Get user by ID.
    
    Requires permission: **users:read**
    """
    user = user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(PermissionChecker("users:create"))]
)
def create_user(
    user_in: UserCreate,
    user_service: UserService = Depends(get_user_service),
    current_user: CurrentUser = None
):
    """
    Create a new user.
    
    Requires permission: **users:create**
    
    - **email**: Valid email address
    - **username**: Unique username
    - **password**: Password (minimum 8 characters)
    - **role_ids**: List of role IDs to assign
    """
    user = user_service.create(user_in)
    return user


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(PermissionChecker("users:update"))]
)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    user_service: UserService = Depends(get_user_service),
    current_user: CurrentUser = None
):
    """
    Update user information.
    
    Requires permission: **users:update**
    
    Can update:
    - Email
    - Username
    - Full name
    - Password
    - Active status
    - Roles
    """
    updated_user = user_service.update(user_id, user_update)
    return updated_user


@router.delete(
    "/{user_id}",
    response_model=Message,
    dependencies=[Depends(PermissionChecker("users:delete"))]
)
def delete_user(
    user_id: int,
    user_service: UserService = Depends(get_user_service),
    current_user: CurrentUser = None
):
    """
    Delete a user.
    
    Requires permission: **users:delete**
    """
    # Prevent self-deletion
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    user_service.delete(user_id)
    return Message(message="User deleted successfully")


@router.get(
    "/{user_id}/permissions",
    response_model=List[str],
    dependencies=[Depends(PermissionChecker("users:read"))]
)
def get_user_permissions(
    user_id: int,
    user_service: UserService = Depends(get_user_service)
):
    """
    Get all permissions for a specific user.
    
    Requires permission: **users:read**
    """
    user = user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user.get_all_permissions()
