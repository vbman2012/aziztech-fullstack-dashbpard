# Management System API

Production-ready FastAPI backend with authentication, authorization, and role-based access control (RBAC).

## Features

✅ **Authentication & Authorization**

- JWT-based authentication with access and refresh tokens
- Role-based access control (RBAC)
- Fine-grained permissions system
- Superuser support

✅ **User Management**

- Complete CRUD operations
- User registration and login
- Profile management
- Password hashing with bcrypt

✅ **Advanced Architecture**

- Clean architecture with separation of concerns
- SOLID principles
- Type hints throughout
- Service layer pattern
- Dependency injection

✅ **Security**

- Password hashing (bcrypt)
- JWT tokens (access + refresh)
- CORS configuration
- Permission-based access control

✅ **Modern Tooling**

- [Ruff](https://docs.astral.sh/ruff/) - Fast linting & formatting
- [Pyright](https://github.com/microsoft/pyright) - Type checking
- [Pytest](https://pytest.org/) - Testing with coverage
- [uv](https://github.com/astral-sh/uv) - Fast package management

## Quick Start

### 1. Setup Environment

```bash
# Copy environment file
cp .env.example .env

# Edit .env with your configuration
nano .env
```

### 2. Install Dependencies

```bash
# Using uv (recommended)
uv sync

# Or from the monorepo root:
pnpm api:install
```

### 3. Initialize Database

**Using Migrations (Recommended for Production)**:

```bash
# Initialize database with migrations and default data
uv run python scripts/init_db_with_migrations.py
```

**Using Direct Init (Development Only)**:

```bash
# Initialize database with default data (no migrations)
uv run python -m app.db.init_db
```

**Using Interactive Manager**:

```bash
# Launch interactive database manager
./scripts/db-manager.sh
```

This creates:

- Database tables via migrations
- Default permissions (users:_, roles:_, permissions:\*)
- Default roles (admin, user, moderator)
- Superuser account (see .env for credentials)

### 4. Run Server

```bash
# Development server with auto-reload
uvicorn app.main:app --reload

# Or use the run script
chmod +x run.sh
./run.sh
```

Server will be available at:

- **API**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Default Credentials

After initialization, you can login with:

- **Email**: admin@pdfservices.com
- **Password**: changeme123

⚠️ **IMPORTANT**: Change these credentials in production!

## API Endpoints

### Authentication (`/api/v1/auth`)

- `POST /register` - Register new user
- `POST /login` - Login and get tokens
- `POST /refresh` - Refresh access token
- `GET /me` - Get current user info
- `POST /logout` - Logout

### Users (`/api/v1/users`)

- `GET /users` - List users (requires `users:read`)
- `GET /users/me` - Get current user profile
- `PATCH /users/me` - Update current user profile
- `GET /users/{id}` - Get user by ID (requires `users:read`)
- `POST /users` - Create user (requires `users:create`)
- `PATCH /users/{id}` - Update user (requires `users:update`)
- `DELETE /users/{id}` - Delete user (requires `users:delete`)
- `GET /users/{id}/permissions` - Get user permissions

### Admin (`/api/v1/admin`)

**Roles**:

- `GET /admin/roles` - List roles (requires `roles:read`)
- `GET /admin/roles/{id}` - Get role by ID
- `POST /admin/roles` - Create role (requires `roles:create`)
- `PATCH /admin/roles/{id}` - Update role (requires `roles:update`)
- `DELETE /admin/roles/{id}` - Delete role (requires `roles:delete`)

**Permissions**:

- `GET /admin/permissions` - List permissions (requires `permissions:read`)
- `GET /admin/permissions/{id}` - Get permission by ID
- `POST /admin/permissions` - Create permission (superuser only)
- `DELETE /admin/permissions/{id}` - Delete permission (superuser only)

## Architecture

```
api/
├── app/
│   ├── core/           # Core functionality
│   │   ├── config.py   # Settings & environment
│   │   └── security.py # JWT & password hashing
│   ├── models/         # SQLAlchemy models
│   │   └── user.py     # User, Role, Permission models
│   ├── schemas/        # Pydantic schemas
│   │   └── user.py     # Request/response schemas
│   ├── services/       # Business logic
│   │   └── user_service.py
│   ├── routers/        # API endpoints
│   │   ├── auth.py     # Authentication
│   │   └── users.py    # User management
│   ├── internal/       # Admin endpoints
│   │   └── admin.py    # Roles & permissions
│   ├── db/             # Database
│   │   ├── database.py # DB connection
│   │   └── init_db.py  # Initialization
│   ├── dependencies.py # Dependency injection
│   └── main.py         # FastAPI app
├── requirements.txt
├── .env.example
└── run.sh
```

## Permissions System

Permissions follow the format: `resource:action`

**Default Permissions**:

- `users:create`, `users:read`, `users:update`, `users:delete`
- `roles:create`, `roles:read`, `roles:update`, `roles:delete`
- `permissions:read`

**Default Roles**:

- **admin**: Full user management access
- **user**: Basic user (default for new users)
- **moderator**: Read-only access to users and roles

## Usage Examples

### Register a New User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "johndoe",
    "password": "secure123",
    "full_name": "John Doe"
  }'
```

### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin@pdfservices.com",
    "password": "changeme123"
  }'
```

### Access Protected Endpoint

```bash
curl -X GET "http://localhost:8000/api/v1/users" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Environment Variables

See `.env.example` for all available configuration options.

Key settings:

- `SECRET_KEY` - JWT secret (change in production!)
- `DATABASE_URL` - Database connection string
- `ALLOWED_ORIGINS` - CORS allowed origins
- `ACCESS_TOKEN_EXPIRE_MINUTES` - Token expiration time

## Development

### Type Checking

```bash
pip install mypy
mypy app/
```

### Code Formatting

```bash
pip install black
black app/
```

### Testing

```bash
pip install pytest pytest-asyncio httpx
pytest
```

## Production Deployment

1. **Change default credentials** in `.env`
2. **Generate secure SECRET_KEY**: `openssl rand -hex 32`
3. **Use production database** (PostgreSQL recommended)
4. **Set DEBUG=False**
5. **Configure proper CORS origins**
6. **Use production ASGI server**:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Database Migrations

This project uses **Alembic** for database migrations, providing a robust way to manage schema changes across development and production environments.

### Quick Migration Commands

```bash
# Create auto-generated migration
python scripts/migrate.py create-auto "description of changes"

# Apply all pending migrations
python scripts/migrate.py upgrade

# Check migration status
python scripts/migrate.py check

# Show migration history
python scripts/migrate.py history

# Rollback last migration
python scripts/migrate.py downgrade

# Interactive manager (easiest)
./scripts/db-manager.sh
```

### Migration Workflow

**Development**:

1. Modify models in `app/models/`
2. Generate migration: `python scripts/migrate.py create-auto "add email verification"`
3. Review generated migration in `app/db/migrations/versions/`
4. Apply migration: `python scripts/migrate.py upgrade`
5. Commit both model and migration files

**Production**:

1. Backup database
2. Review pending migrations: `python scripts/migrate.py history`
3. Apply migrations: `python scripts/migrate.py upgrade`
4. Verify application

### Migration Safety Features

✅ **Backup Reminders** - Automatic prompts for production databases
✅ **SQL Preview** - View SQL before executing: `python scripts/migrate.py upgrade-sql`
✅ **Rollback Support** - Downgrade capability with confirmation prompts
✅ **Status Checking** - Verify database version and pending migrations
✅ **Interactive Manager** - User-friendly menu for all operations

### Migration Files

Migrations are stored in `app/db/migrations/versions/` with timestamped filenames:

```
2024_01_25_1234-abc123_initial_tables.py
2024_01_26_0915-def456_add_permissions.py
```

See [app/db/migrations/README.md](app/db/migrations/README.md) for detailed migration documentation.

## Technology Stack

- **FastAPI** - Modern web framework
- **SQLAlchemy** - ORM
- **Alembic** - Database migrations
- **Pydantic** - Data validation
- **JWT** - Authentication
- **Bcrypt** - Password hashing
- **Uvicorn** - ASGI server

## License

MIT
