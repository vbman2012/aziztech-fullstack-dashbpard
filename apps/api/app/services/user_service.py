"""
User service with business logic.
Follows Single Responsibility and Dependency Inversion principles.
"""
from typing import List, Optional

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.user import User, Role, Permission
from app.schemas.user import UserCreate, UserUpdate, RoleCreate, RoleUpdate
from app.core.security import hash_password, verify_password


class UserService:
    """Service class for user-related business logic."""
    
    def __init__(self, db: Session):
        """
        Initialize service with database session.
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
    
    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return self.db.query(User).filter(User.email == email).first()
    
    def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        return self.db.query(User).filter(User.username == username).first()
    
    def get_by_username_or_email(self, identifier: str) -> Optional[User]:
        """Get user by username or email."""
        return self.db.query(User).filter(
            (User.username == identifier) | (User.email == identifier)
        ).first()
    
    def get_multi(self, skip: int = 0, limit: int = 100) -> tuple[List[User], int]:
        """
        Get multiple users with pagination.
        
        Returns:
            Tuple of (users list, total count)
        """
        query = self.db.query(User)
        total = query.count()
        users = query.offset(skip).limit(limit).all()
        return users, total
    
    def create(self, user_in: UserCreate) -> User:
        """
        Create a new user.
        
        Args:
            user_in: User creation data
            
        Returns:
            Created user instance
            
        Raises:
            HTTPException: If username or email already exists
        """
        # Check for existing user
        if self.get_by_email(user_in.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        if self.get_by_username(user_in.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        
        # Create user
        db_user = User(
            email=user_in.email,
            username=user_in.username,
            hashed_password=hash_password(user_in.password),
            full_name=user_in.full_name
        )
        
        # Assign roles
        if user_in.role_ids:
            roles = self.db.query(Role).filter(Role.id.in_(user_in.role_ids)).all()
            db_user.roles = roles
        else:
            # Assign default role if exists
            default_role = self.db.query(Role).filter(Role.is_default == True).first()
            if default_role:
                db_user.roles = [default_role]
        
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        
        return db_user
    
    def update(self, user_id: int, user_in: UserUpdate) -> User:
        """
        Update user information.
        
        Args:
            user_id: User ID to update
            user_in: Update data
            
        Returns:
            Updated user instance
            
        Raises:
            HTTPException: If user not found or validation fails
        """
        db_user = self.get_by_id(user_id)
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Update fields
        update_data = user_in.model_dump(exclude_unset=True)
        
        # Check for email/username uniqueness if changed
        if "email" in update_data and update_data["email"] != db_user.email:
            if self.get_by_email(update_data["email"]):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
                )
        
        if "username" in update_data and update_data["username"] != db_user.username:
            if self.get_by_username(update_data["username"]):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already taken"
                )
        
        # Handle password hashing
        if "password" in update_data:
            update_data["hashed_password"] = hash_password(update_data.pop("password"))
        
        # Handle role updates
        if "role_ids" in update_data:
            role_ids = update_data.pop("role_ids")
            roles = self.db.query(Role).filter(Role.id.in_(role_ids)).all()
            db_user.roles = roles
        
        # Apply updates
        for field, value in update_data.items():
            setattr(db_user, field, value)
        
        self.db.commit()
        self.db.refresh(db_user)
        
        return db_user
    
    def delete(self, user_id: int) -> None:
        """
        Delete a user.
        
        Args:
            user_id: User ID to delete
            
        Raises:
            HTTPException: If user not found
        """
        db_user = self.get_by_id(user_id)
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        self.db.delete(db_user)
        self.db.commit()
    
    def authenticate(self, username: str, password: str) -> Optional[User]:
        """
        Authenticate user with username/email and password.
        
        Args:
            username: Username or email
            password: Plain text password
            
        Returns:
            User if authenticated, None otherwise
        """
        user = self.get_by_username_or_email(username)
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        if not user.is_active:
            return None
        
        return user


class RoleService:
    """Service class for role management."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, role_id: int) -> Optional[Role]:
        """Get role by ID."""
        return self.db.query(Role).filter(Role.id == role_id).first()
    
    def get_by_name(self, name: str) -> Optional[Role]:
        """Get role by name."""
        return self.db.query(Role).filter(Role.name == name).first()
    
    def get_multi(self, skip: int = 0, limit: int = 100) -> List[Role]:
        """Get multiple roles."""
        return self.db.query(Role).offset(skip).limit(limit).all()
    
    def create(self, role_in: RoleCreate) -> Role:
        """Create a new role."""
        if self.get_by_name(role_in.name):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Role name already exists"
            )
        
        # Create role
        db_role = Role(
            name=role_in.name,
            description=role_in.description,
            is_default=role_in.is_default
        )
        
        # Assign permissions
        if role_in.permission_ids:
            permissions = self.db.query(Permission).filter(
                Permission.id.in_(role_in.permission_ids)
            ).all()
            db_role.permissions = permissions
        
        self.db.add(db_role)
        self.db.commit()
        self.db.refresh(db_role)
        
        return db_role
    
    def update(self, role_id: int, role_in: RoleUpdate) -> Role:
        """Update role."""
        db_role = self.get_by_id(role_id)
        if not db_role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        
        update_data = role_in.model_dump(exclude_unset=True)
        
        # Check name uniqueness
        if "name" in update_data and update_data["name"] != db_role.name:
            if self.get_by_name(update_data["name"]):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Role name already exists"
                )
        
        # Handle permission updates
        if "permission_ids" in update_data:
            permission_ids = update_data.pop("permission_ids")
            permissions = self.db.query(Permission).filter(
                Permission.id.in_(permission_ids)
            ).all()
            db_role.permissions = permissions
        
        for field, value in update_data.items():
            setattr(db_role, field, value)
        
        self.db.commit()
        self.db.refresh(db_role)
        
        return db_role
    
    def delete(self, role_id: int) -> None:
        """Delete role."""
        db_role = self.get_by_id(role_id)
        if not db_role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        
        self.db.delete(db_role)
        self.db.commit()


class PermissionService:
    """Service class for permission management."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, permission_id: int) -> Optional[Permission]:
        """Get permission by ID."""
        return self.db.query(Permission).filter(Permission.id == permission_id).first()
    
    def get_by_name(self, name: str) -> Optional[Permission]:
        """Get permission by name."""
        return self.db.query(Permission).filter(Permission.name == name).first()
    
    def get_multi(self, skip: int = 0, limit: int = 100) -> List[Permission]:
        """Get multiple permissions."""
        return self.db.query(Permission).offset(skip).limit(limit).all()
    
    def create(self, permission_in) -> Permission:
        """Create a new permission."""
        if self.get_by_name(permission_in.name):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Permission already exists"
            )
        
        db_permission = Permission(**permission_in.model_dump())
        self.db.add(db_permission)
        self.db.commit()
        self.db.refresh(db_permission)
        
        return db_permission
    
    def delete(self, permission_id: int) -> None:
        """Delete permission."""
        db_permission = self.get_by_id(permission_id)
        if not db_permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Permission not found"
            )
        
        self.db.delete(db_permission)
        self.db.commit()
