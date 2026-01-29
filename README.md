# pdf-services Monorepo

A modern Turborepo monorepo for the Management System application.

## Structure

```
pdf-services/
├── apps/
│   ├── api/              # FastAPI backend (Python 3.12+, uv)
│   └── web/              # Nuxt 4 web application (pnpm)
├── packages/
│   ├── eslint-config/    # Shared ESLint configurations
│   ├── typescript-config/# Shared TypeScript configurations
│   ├── types/            # Shared TypeScript types
│   └── utils/            # Shared utility functions
├── turbo.json            # Turborepo configuration
├── pnpm-workspace.yaml   # PNPM workspace configuration
└── package.json          # Root package.json
```

## Getting Started

### Prerequisites

- Node.js >= 20.0.0
- pnpm >= 10.0.0
- Python >= 3.12
- [uv](https://github.com/astral-sh/uv) (Python package manager)

### Installation

```bash
# Install frontend dependencies
pnpm install

# Install API dependencies
pnpm api:install
# Or: cd apps/api && uv sync
```

### Development

```bash
# Start all services (web + api)
pnpm dev:all

# Start only web
pnpm dev:web

# Start only API
pnpm dev:api
```

## Scripts

### General

| Command             | Description                                   |
| ------------------- | --------------------------------------------- |
| `pnpm build`        | Build all packages and apps                   |
| `pnpm dev`          | Start development servers (Turborepo managed) |
| `pnpm dev:all`      | Start web + API servers concurrently          |
| `pnpm lint`         | Lint all packages                             |
| `pnpm lint:fix`     | Lint and fix all packages                     |
| `pnpm typecheck`    | Type check all packages                       |
| `pnpm test`         | Run tests across all packages                 |
| `pnpm clean`        | Clean all build outputs                       |
| `pnpm clean:turbo`  | Clean Turborepo cache only                    |
| `pnpm format`       | Format all files with Prettier                |
| `pnpm format:check` | Check formatting without changes              |

### Frontend (web)

| Command            | Description               |
| ------------------ | ------------------------- |
| `pnpm dev:web`     | Start Nuxt dev server     |
| `pnpm build:web`   | Build Nuxt for production |
| `pnpm preview:web` | Preview production build  |

### Backend (API)

| Command                 | Description                              |
| ----------------------- | ---------------------------------------- |
| `pnpm dev:api`          | Start FastAPI dev server with hot reload |
| `pnpm lint:api`         | Lint API with Ruff                       |
| `pnpm typecheck:api`    | Type check API with Pyright              |
| `pnpm test:api`         | Run API tests with pytest                |
| `pnpm test:cov`         | Run API tests with coverage              |
| `pnpm format:api`       | Format API code with Ruff                |
| `pnpm api:install`      | Install/sync Python dependencies         |
| `pnpm api:migrate`      | Run database migrations                  |
| `pnpm api:migrate:new`  | Create new migration                     |
| `pnpm api:migrate:down` | Rollback last migration                  |
| `pnpm api:db:reset`     | Reset database (delete + migrate)        |

### Packages

| Command               | Description               |
| --------------------- | ------------------------- |
| `pnpm build:packages` | Build all shared packages |
| `pnpm dev:packages`   | Watch mode for packages   |

## Packages

### @pdf-services/web

The main Nuxt.js web application.

### @pdf-services/types

Shared TypeScript type definitions for API responses, DataTable, and more.

### @pdf-services/utils

Shared utility functions including Zod validation schemas and helpers.

### @pdf-services/typescript-config

Shared TypeScript configurations for all packages.

### @pdf-services/eslint-config

Shared ESLint configurations for all packages.

## Adding a New Package

1. Create a new directory in `packages/`
2. Initialize with a `package.json` that includes the `@pdf-services/` scope
3. Add the package to your app's dependencies using `workspace:*`
4. Run `pnpm install` to link the packages

## Adding a New App

1. Create a new directory in `apps/`
2. Set up your app with appropriate build scripts
3. Add workspace dependencies as needed
4. Configure turbo tasks in `turbo.json` if needed
