#!/usr/bin/env python
"""
Migration management script with enhanced features for development and production.
"""
import sys
import subprocess
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import settings


class MigrationManager:
    """Manage database migrations with enhanced safety features."""
    
    @staticmethod
    def run_command(command: list[str], check: bool = True) -> subprocess.CompletedProcess:
        """Run a shell command and return the result."""
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=check
            )
            if result.stdout:
                print(result.stdout)
            return result
        except subprocess.CalledProcessError as e:
            print(f"❌ Error: {e.stderr}")
            raise
    
    def create_migration(self, message: str, autogenerate: bool = True):
        """Create a new migration."""
        print(f"📝 Creating migration: {message}")
        
        cmd = ["alembic", "revision"]
        if autogenerate:
            cmd.append("--autogenerate")
        cmd.extend(["-m", message])
        
        self.run_command(cmd)
        print("✅ Migration created successfully")
    
    def upgrade(self, revision: str = "head", sql: bool = False):
        """Upgrade database to a specific revision."""
        if sql:
            print("📜 Generating SQL for upgrade...")
            self.run_command(["alembic", "upgrade", revision, "--sql"])
        else:
            print(f"⬆️  Upgrading to: {revision}")
            self.run_command(["alembic", "upgrade", revision])
            print("✅ Database upgraded successfully")
    
    def downgrade(self, revision: str = "-1"):
        """Downgrade database to a specific revision."""
        print(f"⬇️  Downgrading to: {revision}")
        
        # Show what will be downgraded
        self.show_current()
        
        confirm = input("⚠️  Are you sure you want to downgrade? (yes/no): ")
        if confirm.lower() != "yes":
            print("❌ Downgrade cancelled")
            return
        
        self.run_command(["alembic", "downgrade", revision])
        print("✅ Database downgraded successfully")
    
    def show_current(self):
        """Show current migration version."""
        print("📍 Current migration:")
        self.run_command(["alembic", "current"])
    
    def show_history(self, verbose: bool = False):
        """Show migration history."""
        print("📚 Migration history:")
        cmd = ["alembic", "history"]
        if verbose:
            cmd.append("--verbose")
        self.run_command(cmd)
    
    def show_heads(self):
        """Show current heads."""
        print("🎯 Current heads:")
        self.run_command(["alembic", "heads"])
    
    def stamp(self, revision: str):
        """Stamp database with a specific revision."""
        print(f"🏷️  Stamping database with revision: {revision}")
        self.run_command(["alembic", "stamp", revision])
        print("✅ Database stamped successfully")
    
    def check(self):
        """Check if database is up to date."""
        print("🔍 Checking migration status...")
        
        # Get current revision
        result = self.run_command(["alembic", "current"], check=False)
        current = result.stdout.strip()
        
        # Get head revision
        result = self.run_command(["alembic", "heads"], check=False)
        head = result.stdout.strip()
        
        if current == head:
            print("✅ Database is up to date")
        else:
            print("⚠️  Database needs migration")
            print(f"   Current: {current}")
            print(f"   Latest:  {head}")
            return False
        return True
    
    def backup_reminder(self):
        """Remind to backup database in production."""
        if "sqlite" not in settings.DATABASE_URL.lower():
            print("\n⚠️  IMPORTANT: Make sure you have a backup of your database!")
            print("   Recommended: pg_dump, mysqldump, or your cloud provider's backup")
            confirm = input("   Have you backed up your database? (yes/no): ")
            if confirm.lower() != "yes":
                print("❌ Please backup your database first")
                sys.exit(1)


def main():
    """Main CLI interface."""
    manager = MigrationManager()
    
    if len(sys.argv) < 2:
        print("Usage: python scripts/migrate.py <command> [options]")
        print("\nCommands:")
        print("  create <message>     - Create new migration")
        print("  create-auto <message> - Auto-generate migration from models")
        print("  upgrade [revision]   - Upgrade to revision (default: head)")
        print("  upgrade-sql [rev]    - Show SQL for upgrade")
        print("  downgrade [revision] - Downgrade to revision (default: -1)")
        print("  current              - Show current revision")
        print("  history              - Show migration history")
        print("  history-v            - Show verbose migration history")
        print("  heads                - Show current heads")
        print("  stamp <revision>     - Stamp database with revision")
        print("  check                - Check if database is up to date")
        print("\nExamples:")
        print("  python scripts/migrate.py create-auto 'add user email verification'")
        print("  python scripts/migrate.py upgrade")
        print("  python scripts/migrate.py downgrade -1")
        print("  python scripts/migrate.py check")
        sys.exit(1)
    
    command = sys.argv[1]
    
    try:
        if command == "create":
            if len(sys.argv) < 3:
                print("❌ Error: Message required")
                sys.exit(1)
            manager.create_migration(sys.argv[2], autogenerate=False)
        
        elif command == "create-auto":
            if len(sys.argv) < 3:
                print("❌ Error: Message required")
                sys.exit(1)
            manager.create_migration(sys.argv[2], autogenerate=True)
        
        elif command == "upgrade":
            manager.backup_reminder()
            revision = sys.argv[2] if len(sys.argv) > 2 else "head"
            manager.upgrade(revision)
        
        elif command == "upgrade-sql":
            revision = sys.argv[2] if len(sys.argv) > 2 else "head"
            manager.upgrade(revision, sql=True)
        
        elif command == "downgrade":
            manager.backup_reminder()
            revision = sys.argv[2] if len(sys.argv) > 2 else "-1"
            manager.downgrade(revision)
        
        elif command == "current":
            manager.show_current()
        
        elif command == "history":
            manager.show_history()
        
        elif command == "history-v":
            manager.show_history(verbose=True)
        
        elif command == "heads":
            manager.show_heads()
        
        elif command == "stamp":
            if len(sys.argv) < 3:
                print("❌ Error: Revision required")
                sys.exit(1)
            manager.stamp(sys.argv[2])
        
        elif command == "check":
            manager.check()
        
        else:
            print(f"❌ Unknown command: {command}")
            sys.exit(1)
    
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
