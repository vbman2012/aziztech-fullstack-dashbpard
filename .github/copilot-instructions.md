# Management System - AI Coding Agent Instructions

# Copilot Instructions

You are working in a production-grade repository.

Stack:

- Python 3.12 + FastAPI
- uv for dependency management
- Nuxt 4.2 + Nuxt UI v4 + Tailwind CSS

---

## Core Engineering Principles

- SOLID principles are mandatory
- Follow Clean Architecture boundaries
- Prefer composition over inheritance
- Explicit is better than implicit

---

## General Rules

- Minimal diffs only
- No speculative features
- No abstractions without usage
- No magic behavior
- No global state

---

## Backend (FastAPI)

- Routers only handle HTTP concerns
- Business logic lives in services
- Services depend on abstractions, not implementations
- Use dependency injection for I/O
- One responsibility per module
- Functions < 50 lines unless justified
- Explicit return types

---

## Models & Validation

- Pydantic models for I/O only
- Domain models must be framework-agnostic
- No ORM models leaking into API schemas

---

## uv Rules

- Use `uv add` / `uv remove`
- Do not suggest pip, poetry, or conda
- Lock file changes must be intentional

---

## Frontend (Nuxt)

- Pages orchestrate, components render
- Composables contain logic only
- No business logic inside components
- Prefer Nuxt UI components
- Tailwind only, no custom CSS

---

## Cost & Maintainability

- Fewer files > many tiny files
- Prefer clarity over patterns
- Avoid overengineering
- Avoid unnecessary comments

---

## Safety

- Never hardcode secrets
- No auth, CORS, or security changes unless requested
- Assume production environment

---

## When Requirements Are Unclear

Ask ONE question and stop.

## When Unsure

- Stop
- Ask ONE clear question
- Do not guess

## Safety

- Do NOT suggest insecure defaults
- Never hardcode secrets, tokens, or credentials
- Assume this project may run on production servers

## Workflow

- Make small, focused changes
- Explain reasoning briefly in comments only when needed
- Ask for clarification if requirements are ambiguous

## Project Overview

This is a **monorepo** for a Management System application with two independent services:

- **`api/`**: Python backend with FastAPI (Python 3.12+, modern REST API architecture)
- **`web/`**: Nuxt 4 frontend dashboard (TypeScript, Nuxt UI, Tailwind CSS 4)

**Key Insight**: These are separate, decoupled applications. There's no shared code between `api/` and `web/`. Each has its own dependencies, build system, and runtime. The API serves as a robust REST API for the Nuxt dashboard.

## Architecture & Project Structure

```
/
├── api/              # FastAPI backend service
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI app initialization
│   │   ├── dependencies.py  # Shared dependencies/injections
│   │   ├── routers/         # API route handlers
│   │   │   ├── __init__.py
│   │   │   ├── users.py     # User endpoints
│   │   │   └── items.py     # Item/resource endpoints
│   │   ├── internal/        # Internal/admin routes
│   │   │   ├── __init__.py
│   │   │   └── admin.py
│   │   ├── core/            # Core functionality
│   │   │   ├── __init__.py
│   │   │   ├── config.py    # Settings & environment
│   │   │   └── security.py  # Auth & security utilities
│   │   ├── models/          # Database models (SQLAlchemy/etc)
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   └── item.py
│   │   ├── schemas/         # Pydantic schemas (request/response)
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   └── item.py
│   │   ├── services/        # Business logic layer
│   │   │   ├── __init__.py
│   │   │   ├── user_service.py
│   │   │   └── item_service.py
│   │   └── db/              # Database configuration
│   │       ├── __init__.py
│   │       ├── database.py  # DB connection & session
│   │       └── migrations/  # Alembic migrations
│   ├── tests/               # Test suite
│   │   ├── __init__.py
│   │   ├── test_main.py
│   │   ├── test_users.py
│   │   └── test_items.py
│   ├── .env                 # Environment variables
│   ├── .gitignore
│   ├── requirements.txt     # Python dependencies
│   ├── README.md
│   └── run.sh               # Startup script
└── web/              # Nuxt 4 dashboard application
    ├── app/
    │   ├── app.vue        # Root layout with UHeader, UMain, UFooter
    │   ├── pages/         # File-based routing (dashboard pages)
    │   ├── components/    # Vue components (AppLogo.vue, etc.)
    │   ├── composables/   # API client & reusable logic
    │   └── types/         # TypeScript types for API responses
    ├── nuxt.config.ts     # Nuxt configuration
    └── package.json       # pnpm workspace
```

### Explanation of the Structure with Examples

**1. Main Application (app/)**

`main.py`: The entry point of the FastAPI application.

```python
from fastapi import FastAPI
from app.routers import users, items

app = FastAPI()

app.include_router(users.router)
app.include_router(items.router)
```

`dependencies.py`: Contains shared dependencies like database sessions.

```python
from sqlalchemy.orm import Session
from app.db.database import SessionLocal

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**2. Routers (app/routers/)**

Handles API endpoints:

`users.py`:

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas.user import UserCreate
from app.services.user_service import create_user
from app.dependencies import get_db

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserCreate)
def create_new_user(user: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user)
```

**3. Internal (app/internal/)**

Contains internal, non-public endpoints, such as an admin panel.

`admin.py`:

```python
from fastapi import APIRouter

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/dashboard")
def get_admin_dashboard():
    return {"message": "Admin Dashboard"}
```

**4. Core (app/core/)**

Holds configurations and security settings:

`config.py`:

```python
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
SECRET_KEY = os.getenv("SECRET_KEY")
```

`security.py`:

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)
```

**5. Models (app/models/)**

Defines SQLAlchemy models:

`user.py`:

```python
from sqlalchemy import Column, Integer, String
from app.db.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
```

**6. Schemas (app/schemas/)**

Pydantic models for data validation:

`user.py`:

```python
from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str
```

**7. Services (app/services/)**

Contains business logic separate from API routes:

`user_service.py`:

```python
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import hash_password

def create_user(db: Session, user: UserCreate):
    db_user = User(username=user.username, password_hash=hash_password(user.password))
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
```

**8. Database (app/db/)**

`database.py`:

```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import DATABASE_URL

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
```

**9. Tests (tests/)**

Includes unit and integration tests:

`test_users.py`:

```python
def test_create_user():
    response = client.post("/users/", json={"username": "testuser", "password": "testpass"})
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"
```

**Conclusion**

By structuring your FastAPI project properly, you ensure better scalability, maintainability, and testability. Following this structure allows developers to collaborate efficiently and keep the code clean and organized.

## Package Management & Dependencies

### Frontend (web/)

- **Package Manager**: `pnpm@10.28.1` (enforced via `packageManager` field)
- **Never use npm or yarn** - this project requires pnpm
- **Workspace Configuration**: Uses `pnpm-workspace.yaml` with ignored built dependencies:
  - `@parcel/watcher`, `@tailwindcss/oxide`, `esbuild`, `unrs-resolver`, `vue-demi`
- **Key Dependencies**:
  - `@nuxt/ui@4.x` (component system)
  - `nuxt@4.2.2`
  - `tailwindcss@4.1.18`

### Backend (api/)

- **Package Manager**: `uv` (enforced - fast Python package installer and resolver)
- **Never use pip or venv directly** - this project uses `uv` for all Python dependency management
- **Framework**: FastAPI (latest stable version)
- **Python**: 3.12+ required
- **Key Dependencies**:
  - `fastapi` - Modern async web framework
  - `uvicorn[standard]` - ASGI server with WebSocket support
  - `pydantic` (v2+) - Data validation
  - `pydantic-settings` - Environment configuration
  - `python-multipart` - File upload support
  - `python-jose[cryptography]` - JWT tokens
  - `passlib[bcrypt]` - Password hashing
  - `sqlalchemy` - SQL toolkit and ORM
  - `alembic` - Database migrations

## Development Workflows

### Frontend Development

```bash
cd web
pnpm install          # Install dependencies
pnpm dev              # Start dev server (http://localhost:3000)
pnpm build            # Production build
pnpm preview          # Preview production build
pnpm lint             # Run ESLint
pnpm typecheck        # TypeScript checking
```

### Backend Development

```bash
cd api

# Install dependencies (first time or after requirements.txt changes)
uv pip install -r requirements.txt

# Run development server
uv run uvicorn app.main:app --reload              # Dev server with auto-reload
uv run uvicorn app.main:app --reload --port 8000  # Specify port (default: 8000)
uv run uvicorn app.main:app --host 0.0.0.0        # Expose to network

# Run migrations
uv run alembic upgrade head                        # Apply migrations
uv run python scripts/migrate.py upgrade           # Using migration manager

# Alternative: use the startup script (handles setup)
./run.sh                                           # Auto-setup and start server
```

**API Documentation**: Auto-generated at `http://localhost:8000/docs` (Swagger UI) and `http://localhost:8000/redoc`

## Code Conventions & Patterns

### Vue/Nuxt Conventions (web/)

- **Components**: Use Nuxt UI components (`UButton`, `UHeader`, `UPageHero`, etc.) - these are auto-imported
- **Auto-imports**: Composables like `useHead()`, `useSeoMeta()` don't need explicit imports
- **Icon System**: Uses Iconify with `@iconify-json/lucide` and `@iconify-json/simple-icons`
  - Icons referenced as `i-lucide-*` or `i-simple-icons-*` (e.g., `i-lucide-arrow-right`)
- **Script Setup**: All Vue components use `<script setup>` composition API
- **Route Rules**: Index route (`/`) is prerendered (`routeRules: { '/': { prerender: true } }`)

### ESLint Configuration (web/)

- Extends `@nuxt/eslint` with custom stylistic rules:
  - `commaDangle: 'never'` - No trailing commas
  - `braceStyle: '1tbs'` - One True Brace Style
- Config at [web/eslint.config.mjs](web/eslint.config.mjs) uses Nuxt's generated config

### SEO & Meta Tags Pattern

```typescript
// Standard pattern in app.vue:
useHead({ meta: [...], link: [...], htmlAttrs: { lang: 'en' } })
useSeoMeta({ title, description, ogTitle, ogDescription, ogImage, twitterCard })
```

### FastAPI Architecture Patterns (api/)

**Modern REST API Structure** - Follow layered architecture:

```python
# app/main.py - FastAPI initialization
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import users, items
from app.internal import admin
from app.core.config import settings

app = FastAPI(title=settings.PROJECT_NAME, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,  # Nuxt dev/prod URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(users.router, prefix="/api/v1")
app.include_router(items.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"])
```

**Route Organization** - Group by resource:

```python
# app/routers/items.py
from fastapi import APIRouter, Depends, UploadFile
from app.schemas.item import ItemCreate, ItemResponse
from app.services.item_service import ItemService
from app.dependencies import get_current_user

router = APIRouter(prefix="/items", tags=["items"])

@router.post("/", response_model=ItemResponse)
async def create_item(
    item_in: ItemCreate,
    current_user = Depends(get_current_user),
    item_service: ItemService = Depends()
):
    return await item_service.create_item(item_in, current_user)
```

**Service Layer Pattern** - Business logic separation:

```python
# app/services/item_service.py
from sqlalchemy.orm import Session
from app.models.item import Item
from app.schemas.item import ItemCreate

class ItemService:
    def __init__(self, db: Session):
        self.db = db

    async def create_item(self, item_data: ItemCreate, user) -> Item:
        # Business logic here
        item = Item(**item_data.dict(), owner_id=user.id)
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item
```

**Pydantic Schemas** - Request/response validation:

```python
# app/schemas/item.py
from pydantic import BaseModel, Field
from datetime import datetime

class ItemBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None

class ItemCreate(ItemBase):
    pass

class ItemResponse(ItemBase):
    id: int
    owner_id: int
    created_at: datetime

    class Config:
        from_attributes = True  # Pydantic v2 (was orm_mode)
```

**Dependency Injection** - Use FastAPI's DI system:

```python
# app/dependencies.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from app.db.database import SessionLocal

security = HTTPBearer()

async def get_current_user(token = Depends(security)):
    # Validate JWT token
    return user

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**Configuration Management** - Pydantic Settings:

```python
# app/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Management System API"
    API_V1_STR: str = "/api/v1"
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000"]
    SECRET_KEY: str

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

**Error Handling** - Custom exception handlers:

```python
from fastapi import HTTPException
from fastapi.responses import JSONResponse

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "status": "error"}
    )
```

### API-Dashboard Integration Patterns

**Nuxt API Client** - Create composable for API calls:

```typescript
// web/app/composables/useApi.ts
export const useApi = () => {
  const config = useRuntimeConfig()
  const baseURL = config.public.apiBase || 'http://localhost:8000/api/v1'

  const apiFetch = $fetch.create({
    baseURL,
    headers: {
      'Content-Type': 'application/json'
    },
    onRequest({ options }) {
      const token = useCookie('auth_token')
      if (token.value) {
        options.headers = {
          ...options.headers,
          Authorization: `Bearer ${token.value}`
        }
      }
    }
  })

  return { apiFetch }
}
```

**Type-Safe API Calls** - Generate TypeScript types from Pydantic schemas:

```typescript
// web/app/types/api.ts
export interface ItemResponse {
  id: number
  title: string
  description: string | null
  owner_id: number
  created_at: string
}

export interface ItemCreate {
  title: string
  description?: string
}
```

**Usage in Components**:

```vue
<script setup lang="ts">
import type { ItemResponse } from '~/types/api'

const { apiFetch } = useApi()
const items = ref<ItemResponse[]>([])

const loadItems = async () => {
  try {
    items.value = await apiFetch('/items')
  } catch (error) {
    // Handle error with UNotification
  }
}

onMounted(() => loadItems())
</script>
```

## Template Context

The `web/` frontend is based on **Nuxt UI Starter Template**. Current content is template/placeholder content:

- Links to external template examples (starter, landing, docs, saas, etc.)
- GitHub links point to `nuxt-ui-templates/starter`
- Demo branding and marketing copy

**When building features**: Replace template content with actual Management System functionality. The structure and component patterns are the foundation to build upon.

## FastAPI Best Practices (api/)

### Code Organization

- **Versioned APIs**: Always use `/api/v1/` prefix for routes
- **Router Groups**: Organize endpoints by resource in `app/routers/` (users.py, items.py, etc.)
- **Service Layer**: Keep business logic separate from route handlers in `app/services/`
- **Schemas First**: Define Pydantic schemas before implementing endpoints

### Performance & Async

- **Use `async/await`**: All database and I/O operations should be async
- **Background Tasks**: Use `BackgroundTasks` for non-blocking operations
- **Connection Pooling**: Configure database connection pools properly

### Security

- **CORS Configuration**: Whitelist only Nuxt app origins (dev + prod)
- **Authentication**: Use JWT tokens with HTTPBearer security
- **Input Validation**: Let Pydantic handle all input validation
- **File Uploads**: Validate file types, sizes, and sanitize filenames

### API Documentation

- **OpenAPI Tags**: Group endpoints with tags for better docs
- **Docstrings**: Add descriptions to route functions
- **Response Models**: Always specify `response_model` for type safety
- **Examples**: Use Pydantic's `Field(examples=[...])` for better API docs

## Common Pitfalls

### Frontend (web/)

- **Don't use npm/yarn** - this breaks the pnpm workspace (use `pnpm` only)
- **Icon imports**: Icons are used via string references (`i-lucide-*`), not component imports
- **Component imports**: Nuxt UI components and custom components in `app/components/` are auto-imported - don't add manual imports
- **API calls**: Always use the `useApi()` composable, never hardcode API URLs

### Backend (api/)

- **Don't use pip/venv** - this breaks the `uv` workflow (use `uv pip install` or `uv run` only)
- **Sync vs Async**: Don't mix sync and async code - use `async def` for all route handlers
- **Pydantic v2**: Use `model_validate()` not `parse_obj()`, `from_attributes=True` not `orm_mode`
- **Type hints**: Always use proper type hints for FastAPI to generate correct OpenAPI docs
- **CORS**: Remember to add Nuxt dev server (`http://localhost:3000`) to allowed origins
- **UV commands**: Always prefix Python commands with `uv run` (e.g., `uv run python script.py`, `uv run alembic upgrade head`)

### General

- **Workspace awareness**: When working in `api/`, stay in Python context; when in `web/`, use Node.js/TypeScript patterns
- **Environment variables**: Backend uses `.env`, frontend uses `.env` with `NUXT_PUBLIC_` prefix for client-side vars

## Key Files Reference

### Frontend (web/)

- [web/nuxt.config.ts](web/nuxt.config.ts) - Nuxt modules, ESLint config, route rules, API proxy
- [web/app/app.vue](web/app/app.vue) - Root layout structure and global SEO
- [web/package.json](web/package.json) - Scripts, dependencies, pnpm enforcement
- [web/app/composables/useApi.ts](web/app/composables/useApi.ts) - API client configuration

### Backend (api/)

- [api/app/main.py](api/app/main.py) - FastAPI app initialization, middleware, routers
- [api/app/core/config.py](api/app/core/config.py) - Settings and environment configuration
- [api/app/dependencies.py](api/app/dependencies.py) - Dependency injection providers
- [api/requirements.txt](api/requirements.txt) - Python dependencies
- [api/main.py](api/main.py) - Backend entry point (minimal)
