# Clean Architecture Boundaries

## Backend Structure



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