"""
User, Role, and Permission database models.
Follows Single Responsibility and Open/Closed principles.
"""

from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Table
from sqlalchemy.orm import Mapped, relationship

from app.db.database import Base

# Association tables for many-to-many relationships
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
)

role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    Column(
        "permission_id", Integer, ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True
    ),
)


class Permission(Base):
    """
    Permission model for fine-grained access control.

    Attributes:
        id: Primary key
        name: Unique permission name (e.g., 'users:read', 'users:create')
        description: Human-readable description
        resource: Resource this permission applies to
        action: Action allowed on the resource
    """

    __tablename__ = "permissions"

    id: Mapped[int] = Column(Integer, primary_key=True, index=True)
    name: Mapped[str] = Column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = Column(String(255))
    resource: Mapped[str] = Column(String(50), nullable=False)  # e.g., 'users', 'pdfs'
    action: Mapped[str] = Column(
        String(50), nullable=False
    )  # e.g., 'create', 'read', 'update', 'delete'

    # Relationships
    roles: Mapped[list["Role"]] = relationship(
        "Role", secondary=role_permissions, back_populates="permissions"
    )

    def __repr__(self) -> str:
        return f"<Permission {self.name}>"


class Role(Base):
    """
    Role model for role-based access control (RBAC).

    Attributes:
        id: Primary key
        name: Unique role name (e.g., 'admin', 'user', 'moderator')
        description: Human-readable description
        is_default: Whether this role is assigned to new users
    """

    __tablename__ = "roles"

    id: Mapped[int] = Column(Integer, primary_key=True, index=True)
    name: Mapped[str] = Column(String(50), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = Column(String(255))
    is_default: Mapped[bool] = Column(Boolean, default=False)

    # Relationships
    users: Mapped[list["User"]] = relationship("User", secondary=user_roles, back_populates="roles")
    permissions: Mapped[list[Permission]] = relationship(
        "Permission",
        secondary=role_permissions,
        back_populates="roles",
        lazy="selectin",  # Eager load permissions
    )

    def has_permission(self, permission_name: str) -> bool:
        """Check if role has a specific permission."""
        return any(perm.name == permission_name for perm in self.permissions)

    def __repr__(self) -> str:
        return f"<Role {self.name}>"


class User(Base):
    """
    User model with authentication and authorization support.

    Attributes:
        id: Primary key
        email: Unique email address
        username: Unique username
        hashed_password: Bcrypt hashed password
        full_name: User's full name
        is_active: Whether user account is active
        is_superuser: Whether user has all permissions
        created_at: Account creation timestamp
        updated_at: Last update timestamp
    """

    __tablename__ = "users"

    id: Mapped[int] = Column(Integer, primary_key=True, index=True)
    email: Mapped[str] = Column(String(255), unique=True, nullable=False, index=True)
    username: Mapped[str] = Column(String(50), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = Column(String(255), nullable=False)
    full_name: Mapped[str | None] = Column(String(255))

    # Status flags
    is_active: Mapped[bool] = Column(Boolean, default=True)
    is_superuser: Mapped[bool] = Column(Boolean, default=False)

    # Two-Factor Authentication (2FA/TOTP)
    totp_secret: Mapped[str | None] = Column(String(32), nullable=True)
    totp_enabled: Mapped[bool] = Column(Boolean, default=False, nullable=False, server_default="0")

    # Timestamps
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relationships
    roles: Mapped[list[Role]] = relationship(
        "Role",
        secondary=user_roles,
        back_populates="users",
        lazy="selectin",  # Eager load roles
    )
    profile: Mapped["UserProfile | None"] = relationship(
        "UserProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def has_role(self, role_name: str) -> bool:
        """Check if user has a specific role."""
        return any(role.name == role_name for role in self.roles)

    def has_permission(self, permission_name: str) -> bool:
        """
        Check if user has a specific permission.
        Superusers have all permissions.
        """
        if self.is_superuser:
            return True

        return any(role.has_permission(permission_name) for role in self.roles)

    def get_all_permissions(self) -> list[str]:
        """Get list of all permission names user has."""
        if self.is_superuser:
            return ["*"]

        permissions = set()
        for role in self.roles:
            permissions.update(perm.name for perm in role.permissions)

        return list(permissions)

    def __repr__(self) -> str:
        return f"<User {self.username}>"
