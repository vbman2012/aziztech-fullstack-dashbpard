"""
Admin router for role and permission management.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.dependencies import (
    CurrentSuperuser,
    PermissionChecker,
    get_user_service
)
from app.services.user_service import RoleService, PermissionService
from app.schemas.user import (
    RoleCreate,
    RoleUpdate,
    RoleResponse,
    PermissionCreate,
    PermissionResponse,
    Message
)
from app.db.database import get_db
from sqlalchemy.orm import Session


router = APIRouter(prefix="/admin", tags=["admin"])


# ============================================================================
# Roles Management
# ============================================================================

@router.get(
    "/roles",
    response_model=List[RoleResponse],
    dependencies=[Depends(PermissionChecker("roles:read"))]
)
def get_roles(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Get all roles.
    
    Requires permission: **roles:read**
    """
    role_service = RoleService(db)
    roles = role_service.get_multi(skip=skip, limit=limit)
    return roles


@router.get(
    "/roles/{role_id}",
    response_model=RoleResponse,
    dependencies=[Depends(PermissionChecker("roles:read"))]
)
def get_role_by_id(
    role_id: int,
    db: Session = Depends(get_db)
):
    """
    Get role by ID.
    
    Requires permission: **roles:read**
    """
    role_service = RoleService(db)
    role = role_service.get_by_id(role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )
    return role


@router.post(
    "/roles",
    response_model=RoleResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(PermissionChecker("roles:create"))]
)
def create_role(
    role_in: RoleCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new role.
    
    Requires permission: **roles:create**
    
    - **name**: Unique role name
    - **description**: Role description
    - **is_default**: Whether to assign to new users
    - **permission_ids**: List of permission IDs
    """
    role_service = RoleService(db)
    role = role_service.create(role_in)
    return role


@router.patch(
    "/roles/{role_id}",
    response_model=RoleResponse,
    dependencies=[Depends(PermissionChecker("roles:update"))]
)
def update_role(
    role_id: int,
    role_update: RoleUpdate,
    db: Session = Depends(get_db)
):
    """
    Update role.
    
    Requires permission: **roles:update**
    """
    role_service = RoleService(db)
    role = role_service.update(role_id, role_update)
    return role


@router.delete(
    "/roles/{role_id}",
    response_model=Message,
    dependencies=[Depends(PermissionChecker("roles:delete"))]
)
def delete_role(
    role_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete role.
    
    Requires permission: **roles:delete**
    """
    role_service = RoleService(db)
    role_service.delete(role_id)
    return Message(message="Role deleted successfully")


# ============================================================================
# Permissions Management
# ============================================================================

@router.get(
    "/permissions",
    response_model=List[PermissionResponse],
    dependencies=[Depends(PermissionChecker("permissions:read"))]
)
def get_permissions(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Get all permissions.
    
    Requires permission: **permissions:read**
    """
    permission_service = PermissionService(db)
    permissions = permission_service.get_multi(skip=skip, limit=limit)
    return permissions


@router.get(
    "/permissions/{permission_id}",
    response_model=PermissionResponse,
    dependencies=[Depends(PermissionChecker("permissions:read"))]
)
def get_permission_by_id(
    permission_id: int,
    db: Session = Depends(get_db)
):
    """
    Get permission by ID.
    
    Requires permission: **permissions:read**
    """
    permission_service = PermissionService(db)
    permission = permission_service.get_by_id(permission_id)
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    return permission


@router.post(
    "/permissions",
    response_model=PermissionResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(CurrentSuperuser)]
)
def create_permission(
    permission_in: PermissionCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new permission.
    
    **Superuser only**
    
    - **name**: Unique permission name (e.g., "users:read")
    - **resource**: Resource name (e.g., "users")
    - **action**: Action name (e.g., "read", "create")
    - **description**: Permission description
    """
    permission_service = PermissionService(db)
    permission = permission_service.create(permission_in)
    return permission


@router.delete(
    "/permissions/{permission_id}",
    response_model=Message,
    dependencies=[Depends(CurrentSuperuser)]
)
def delete_permission(
    permission_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete permission.
    
    **Superuser only**
    """
    permission_service = PermissionService(db)
    permission_service.delete(permission_id)
    return Message(message="Permission deleted successfully")
