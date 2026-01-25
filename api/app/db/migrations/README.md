# Database Migrations

This directory contains Alembic database migrations for the PDF Services API.

## Quick Start

### Create a new migration

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "description of changes"

# Create empty migration
alembic revision -m "description of changes"
```

### Apply migrations

```bash
# Upgrade to latest version
alembic upgrade head

# Upgrade to specific revision
alembic upgrade <revision_id>

# Upgrade by one version
alembic upgrade +1
```

### Rollback migrations

```bash
# Downgrade by one version
alembic downgrade -1

# Downgrade to specific revision
alembic downgrade <revision_id>

# Downgrade all
alembic downgrade base
```

### View migration history

```bash
# Show current revision
alembic current

# Show migration history
alembic history

# Show pending migrations
alembic history --verbose
```

## Migration Workflow

### Development

1. Make changes to your models in `app/models/`
2. Generate migration: `alembic revision --autogenerate -m "add user table"`
3. Review the generated migration in `versions/`
4. Apply migration: `alembic upgrade head`
5. Test your changes
6. Commit both model changes and migration files

### Production

1. Pull latest code with migrations
2. Review migrations: `alembic history`
3. Backup database
4. Apply migrations: `alembic upgrade head`
5. Verify application works correctly

## Best Practices

### Migration Naming

Use descriptive names that explain what the migration does:
- ✅ `add_user_email_verification`
- ✅ `create_roles_and_permissions_tables`
- ❌ `update_db`
- ❌ `migration_1`

### Review Auto-generated Migrations

Always review auto-generated migrations before applying:
- Check for unintended changes
- Verify data type changes are correct
- Add data migrations if needed
- Consider backward compatibility

### Data Migrations

For migrations that require data transformation:

```python
def upgrade() -> None:
    # Schema changes
    op.add_column('users', sa.Column('full_name', sa.String(255)))
    
    # Data migration
    connection = op.get_bind()
    connection.execute(
        "UPDATE users SET full_name = first_name || ' ' || last_name"
    )
    
    # Cleanup
    op.drop_column('users', 'first_name')
    op.drop_column('users', 'last_name')
```

### Testing Migrations

Test both upgrade and downgrade:

```bash
# Test upgrade
alembic upgrade head

# Test downgrade
alembic downgrade -1

# Test upgrade again
alembic upgrade head
```

### Production Safety

1. **Backup first**: Always backup production database before migrating
2. **Test in staging**: Apply migrations to staging environment first
3. **Monitor**: Watch for errors during migration
4. **Rollback plan**: Know how to rollback if issues occur
5. **Minimize downtime**: Consider online schema changes for large tables

## Common Commands

```bash
# Generate initial migration
alembic revision --autogenerate -m "initial tables"

# Apply all pending migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1

# Show current database version
alembic current

# Show migration history
alembic history --verbose

# Stamp database with specific version (without running migration)
alembic stamp head

# Show SQL that would be executed
alembic upgrade head --sql
```

## Troubleshooting

### Migration conflicts

If you have conflicting migrations (multiple heads):

```bash
# Show heads
alembic heads

# Merge heads
alembic merge -m "merge heads" <revision1> <revision2>
```

### Reset migrations

To start fresh (⚠️ destroys data):

```bash
# Downgrade all
alembic downgrade base

# Drop all tables
# (manually or through SQLAlchemy)

# Upgrade to latest
alembic upgrade head
```

### Stamp without running

If you need to mark database at a certain version without running migrations:

```bash
alembic stamp head
```

## Directory Structure

```
migrations/
├── README.md          # This file
├── env.py            # Alembic environment
├── script.py.mako    # Migration template
└── versions/         # Migration files
    ├── 2024_01_25_1234-abc123_initial_tables.py
    └── 2024_01_26_0915-def456_add_permissions.py
```

## Environment Variables

Migrations use the same `.env` file as the application:

```env
DATABASE_URL=postgresql://user:password@localhost/dbname
```

For different environments, use different `.env` files or override:

```bash
DATABASE_URL=postgresql://... alembic upgrade head
```
