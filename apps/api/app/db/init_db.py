"""
Database initialization script.
Creates initial roles and permissions, and first superuser.
"""

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.db.database import SessionLocal, init_db
from app.models.user import Permission, Role, User


def create_permissions(db: Session) -> dict[str, Permission]:
    """Create default permissions."""
    permissions_data = [
        # User permissions
        {
            "name": "users:create",
            "resource": "users",
            "action": "create",
            "description": "Create users",
        },
        {"name": "users:read", "resource": "users", "action": "read", "description": "View users"},
        {
            "name": "users:update",
            "resource": "users",
            "action": "update",
            "description": "Update users",
        },
        {
            "name": "users:delete",
            "resource": "users",
            "action": "delete",
            "description": "Delete users",
        },
        # Role permissions
        {
            "name": "roles:create",
            "resource": "roles",
            "action": "create",
            "description": "Create roles",
        },
        {"name": "roles:read", "resource": "roles", "action": "read", "description": "View roles"},
        {
            "name": "roles:update",
            "resource": "roles",
            "action": "update",
            "description": "Update roles",
        },
        {
            "name": "roles:delete",
            "resource": "roles",
            "action": "delete",
            "description": "Delete roles",
        },
        # Permission permissions
        {
            "name": "permissions:read",
            "resource": "permissions",
            "action": "read",
            "description": "View permissions",
        },
    ]

    permissions = {}
    for perm_data in permissions_data:
        existing = db.query(Permission).filter(Permission.name == perm_data["name"]).first()
        if not existing:
            perm = Permission(**perm_data)
            db.add(perm)
            permissions[perm_data["name"]] = perm
        else:
            permissions[perm_data["name"]] = existing

    db.commit()
    return permissions


def create_roles(db: Session, permissions: dict[str, Permission]) -> dict[str, Role]:
    """Create default roles."""
    roles_data = [
        {
            "name": "admin",
            "description": "Administrator with full access to user management",
            "permissions": [
                "users:create",
                "users:read",
                "users:update",
                "users:delete",
                "roles:create",
                "roles:read",
                "roles:update",
                "roles:delete",
                "permissions:read",
            ],
        },
        {
            "name": "user",
            "description": "Regular user with basic access",
            "permissions": [],
            "is_default": True,
        },
        {
            "name": "moderator",
            "description": "Moderator with read access to users",
            "permissions": ["users:read", "roles:read", "permissions:read"],
        },
    ]

    roles = {}
    for role_data in roles_data:
        existing = db.query(Role).filter(Role.name == role_data["name"]).first()
        if not existing:
            role_perms = [permissions[p] for p in role_data.get("permissions", [])]
            role = Role(
                name=role_data["name"],
                description=role_data["description"],
                is_default=role_data.get("is_default", False),
            )
            role.permissions = role_perms
            db.add(role)
            roles[role_data["name"]] = role
        else:
            roles[role_data["name"]] = existing

    db.commit()
    return roles


def create_superuser(db: Session) -> User:
    """Create first superuser."""
    existing = db.query(User).filter(User.email == settings.FIRST_SUPERUSER_EMAIL).first()
    if existing:
        print(f"⚠️  Superuser already exists: {settings.FIRST_SUPERUSER_EMAIL}")
        return existing

    superuser = User(
        email=settings.FIRST_SUPERUSER_EMAIL,
        username="admin",
        hashed_password=hash_password(settings.FIRST_SUPERUSER_PASSWORD),
        full_name="Administrator",
        is_superuser=True,
        is_active=True,
    )

    db.add(superuser)
    db.commit()
    db.refresh(superuser)

    print(f"✅ Superuser created: {settings.FIRST_SUPERUSER_EMAIL}")
    return superuser


def init_data():
    """Initialize database with default data."""
    print("🔧 Initializing database...")

    # Create tables
    init_db()

    # Create session
    db = SessionLocal()

    try:
        # Create permissions
        print("📝 Creating permissions...")
        permissions = create_permissions(db)
        print(f"✅ Created {len(permissions)} permissions")

        # Create roles
        print("👥 Creating roles...")
        roles = create_roles(db, permissions)
        print(f"✅ Created {len(roles)} roles")

        # Create superuser
        print("👤 Creating superuser...")
        create_superuser(db)

        print("✅ Database initialization complete!")
        print("\n🔑 Login credentials:")
        print(f"   Email: {settings.FIRST_SUPERUSER_EMAIL}")
        print(f"   Password: {settings.FIRST_SUPERUSER_PASSWORD}")
        print("\n⚠️  IMPORTANT: Change the default password in production!")

    except Exception as e:
        print(f"❌ Error during initialization: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_data()
