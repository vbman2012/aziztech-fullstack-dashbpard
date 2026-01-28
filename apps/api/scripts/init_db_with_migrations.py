#!/usr/bin/env python
"""
Initialize database using migrations instead of direct table creation.
This is the recommended approach for production environments.
"""
import sys
import subprocess
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db.init_db import create_permissions, create_roles, create_superuser
from app.db.database import SessionLocal


def run_migrations():
    """Run database migrations."""
    print("🔄 Running database migrations...")
    
    try:
        # Upgrade to head
        result = subprocess.run(
            ["alembic", "upgrade", "head"],
            capture_output=True,
            text=True,
            check=True
        )
        print(result.stdout)
        print("✅ Migrations completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Migration failed: {e.stderr}")
        return False


def init_data():
    """Initialize database with migrations and default data."""
    print("🚀 Initializing database with migrations...")
    
    # Run migrations first
    if not run_migrations():
        print("❌ Failed to run migrations")
        sys.exit(1)
    
    # Create session
    db = SessionLocal()
    
    try:
        # Create permissions
        print("\n📝 Creating permissions...")
        permissions = create_permissions(db)
        print(f"✅ Created {len(permissions)} permissions")
        
        # Create roles
        print("\n👥 Creating roles...")
        roles = create_roles(db, permissions)
        print(f"✅ Created {len(roles)} roles")
        
        # Create superuser
        print("\n👤 Creating superuser...")
        create_superuser(db)
        
        print("\n✅ Database initialization complete!")
        print("\n🎉 Your API is ready to use!")
        
    except Exception as e:
        print(f"❌ Error during initialization: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_data()
