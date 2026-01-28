# Database Migrations Setup Guide

## Overview

This project uses Alembic for database migrations, providing version control for your database schema with enhanced safety features for both development and production environments.

## Installation

### 1. Install uv (if not already installed)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Install Dependencies

```bash
# From the api directory
uv pip install -r requirements.txt
```

### 3. Verify Installation

```bash
uv run alembic --version
```

## Usage

### Option 1: Python Migration Manager (Recommended)

```bash
# Auto-generate migration from model changes
uv run python scripts/migrate.py create-auto "add email verification"

# Apply all pending migrations
uv run python scripts/migrate.py upgrade

# Check migration status
uv run python scripts/migrate.py check

# Show migration history
uv run python scripts/migrate.py history

# Rollback last migration
uv run python scripts/migrate.py downgrade
```

### Option 2: Interactive Shell Manager

```bash
./scripts/db-manager.sh
```

Features:
- ✅ User-friendly menu interface
- ✅ Color-coded output
- ✅ Confirmation prompts for dangerous operations
- ✅ Integrated status checking
- ✅ Complete database initialization

### Option 3: Direct Alembic Commands

```bash
# Create migration
uv run alembic revision --autogenerate -m "description"

# Apply migrations
uv run alembic upgrade head

# Rollback
uv run alembic downgrade -1

# Show current version
uv run alembic current

# Show history
uv run alembic history --verbose
```

## Initial Setup

### First Time Database Setup

**Method 1: With Migrations (Production Ready)**
```bash
uv run python scripts/init_db_with_migrations.py
```

This will:
1. Run all migrations to create tables
2. Create default permissions
3. Create default roles (admin, user, moderator)
4. Create superuser account

**Method 2: Direct Init (Development Only)**
```bash
uv run python -m app.db.init_db
```

**Method 3: Interactive Setup**
```bash
./scripts/db-manager.sh
# Select option 8: Initialize database
```

## Migration Workflow

### Development Workflow

1. **Make Model Changes**
   ```python
   # Edit app/models/user.py or create new model file
   class User(Base):
       email_verified = Column(Boolean, default=False)  # New field
   ```

2. **Create Migration**
   ```bash
   uv run python scripts/migrate.py create-auto "add email verification to users"
   ```

3. **Review Generated Migration**
   ```bash
   # Check app/db/migrations/versions/YYYY_MM_DD_HHMM-hash_description.py
   # Verify upgrade() and downgrade() functions
   ```

4. **Test Migration**
   ```bash
   # Apply migration
   uv run python scripts/migrate.py upgrade
   
   # Test rollback
   uv run python scripts/migrate.py downgrade
   
   # Re-apply
   uv run python scripts/migrate.py upgrade
   ```

5. **Commit**
   ```bash
   git add app/models/ app/db/migrations/versions/
   git commit -m "Add email verification to users"
   ```

### Production Workflow

1. **Pre-Migration**
   ```bash
   # Backup database first!
   pg_dump dbname > backup_$(date +%Y%m%d_%H%M%S).sql
   
   # Or use your cloud provider's backup
   ```

2. **Review Changes**
   ```bash
   # Check what will be applied
   uv run python scripts/migrate.py history
   
   # Preview SQL (doesn't execute)
   uv run python scripts/migrate.py upgrade-sql
   ```

3. **Apply in Staging**
   ```bash
   # Test in staging environment first
   uv run python scripts/migrate.py upgrade
   
   # Verify application works
   curl http://staging-api/health
   ```

4. **Apply in Production**
   ```bash
   # During maintenance window
   uv run python scripts/migrate.py upgrade
   
   # Verify
   uv run python scripts/migrate.py check
   ```

5. **Rollback Plan** (if needed)
   ```bash
   # Rollback to previous version
   uv run python scripts/migrate.py downgrade
   ```

## Advanced Usage

### Creating Data Migrations

For migrations that need to transform data:

```python
# In your migration file
def upgrade() -> None:
    # Add column
    op.add_column('users', sa.Column('full_name', sa.String(255)))
    
    # Migrate data
    connection = op.get_bind()
    connection.execute(
        sa.text("""
            UPDATE users 
            SET full_name = CONCAT(first_name, ' ', last_name)
            WHERE full_name IS NULL
        """)
    )
    
    # Remove old columns
    op.drop_column('users', 'first_name')
    op.drop_column('users', 'last_name')


def downgrade() -> None:
    # Add back old columns
    op.add_column('users', sa.Column('first_name', sa.String(100)))
    op.add_column('users', sa.Column('last_name', sa.String(100)))
    
    # Migrate data back
    connection = op.get_bind()
    connection.execute(
        sa.text("""
            UPDATE users 
            SET 
                first_name = SUBSTRING(full_name, 1, POSITION(' ' IN full_name) - 1),
                last_name = SUBSTRING(full_name, POSITION(' ' IN full_name) + 1)
            WHERE first_name IS NULL
        """)
    )
    
    # Remove new column
    op.drop_column('users', 'full_name')
```

### Handling Migration Conflicts

If multiple developers create migrations:

```bash
# You'll see: Multiple heads
uv run alembic heads

# Merge the heads
uv run alembic merge heads -m "merge feature branches"

# Then upgrade
uv run python scripts/migrate.py upgrade
```

### Stamping Database

If you need to mark database at a specific version without running migrations:

```bash
# Useful when importing existing database
uv run python scripts/migrate.py stamp head
```

### Generating SQL Only

Preview what SQL will be executed:

```bash
# Show SQL for upgrade
uv run python scripts/migrate.py upgrade-sql > migration.sql

# Review the file
cat migration.sql

# Apply manually if needed
psql -U user -d dbname -f migration.sql
```

## Safety Features

### Backup Reminders

The migration scripts automatically remind you to backup:
- ⚠️  For PostgreSQL/MySQL databases
- ✅ Prompts for confirmation
- 🛡️  Prevents accidental data loss

### Confirmation Prompts

Dangerous operations require explicit confirmation:
- Downgrade migrations
- Database reset
- Bulk operations

### SQL Preview

Review SQL before execution:
```bash
python3 scripts/migrate.py upgrade-sql
```

### Rollback Support

Every migration includes downgrade:
```python
def upgrade() -> None:
    # Forward migration
    op.add_column('users', ...)

def downgrade() -> None:
    # Reverse migration
    op.drop_column('users', ...)
```

## Troubleshooting

### Issue: "ModuleNotFoundError"

**Solution**: Install dependencies first
```bash
uv pip install -r requirements.txt
```

### Issue: "Can't locate revision"

**Solution**: Stamp database with current version
```bash
uv run python scripts/migrate.py stamp head
```

### Issue: "Multiple heads detected"

**Solution**: Merge migration branches
```bash
uv run alembic merge heads -m "merge branches"
```

### Issue: Migration fails midway

**Solution**: Rollback and fix
```bash
# Check current state
uv run python scripts/migrate.py current

# Rollback if needed
uv run python scripts/migrate.py downgrade

# Fix the migration file
# Then re-apply
uv run python scripts/migrate.py upgrade
```

### Issue: Need to start fresh

**Solution**: Reset database (⚠️ DELETES DATA)
```bash
./scripts/db-manager.sh
# Select option 9: Reset database
```

## Best Practices

### ✅ DO

- Always review auto-generated migrations
- Test migrations locally before production
- Include both upgrade() and downgrade()
- Use descriptive migration messages
- Commit migrations with related code changes
- Backup before production migrations
- Test rollback procedures

### ❌ DON'T

- Don't edit applied migrations
- Don't skip migration reviews
- Don't ignore downgrade implementations
- Don't apply untested migrations to production
- Don't forget to commit migration files
- Don't lose migration file history

## Environment-Specific Migrations

### Development
```bash
# Faster iteration, SQLite is fine
DATABASE_URL=sqlite:///./dev.db uv run python scripts/migrate.py upgrade
```

### Staging
```bash
# Test with production-like database
DATABASE_URL=postgresql://... uv run python scripts/migrate.py upgrade
```

### Production
```bash
# Use environment variables or .env
uv run python scripts/migrate.py upgrade
```

## Monitoring

### Check Status
```bash
# Quick status check
uv run python scripts/migrate.py check

# Detailed history
uv run python scripts/migrate.py history-v
```

### Continuous Integration

Add to your CI/CD pipeline:
```yaml
# .github/workflows/test.yml
- name: Install uv
  run: curl -LsSf https://astral.sh/uv/install.sh | sh
  
- name: Check migrations
  run: |
    uv pip install -r requirements.txt
    uv run python scripts/migrate.py check
    uv run python scripts/migrate.py upgrade
    uv run pytest
```

## Resources

- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Migration README](app/db/migrations/README.md)

## Support

For issues or questions:
1. Check [Migration README](app/db/migrations/README.md)
2. Review [Alembic Tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
3. Check existing migrations in `app/db/migrations/versions/`
