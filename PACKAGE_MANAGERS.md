# Package Manager Reference

This project uses **specific package managers** for each service. Using the wrong package manager will break the project.

## Backend (api/) - Use `uv` ONLY

### Installation

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Common Commands

```bash
cd api

# Install dependencies
uv pip install -r requirements.txt

# Run Python scripts
uv run python scripts/migrate.py check
uv run python -m app.db.init_db

# Run development server
uv run uvicorn app.main:app --reload

# Run Alembic migrations
uv run alembic upgrade head
uv run alembic revision --autogenerate -m "description"

# Quick start (handles everything)
./run.sh
```

### ❌ Don't Use

```bash
# NEVER use these for this project:
pip install                    # ❌ Use: uv pip install
python script.py              # ❌ Use: uv run python script.py
alembic upgrade head          # ❌ Use: uv run alembic upgrade head
python -m venv venv           # ❌ UV handles environment automatically
```

### Why `uv`?

- **Fast**: 10-100x faster than pip
- **Reliable**: Better dependency resolution
- **Simple**: No need to manage virtual environments manually
- **Consistent**: Same environment across all developers

## Frontend (web/) - Use `pnpm` ONLY

### Installation

```bash
# pnpm is enforced via packageManager field in package.json
# npm will automatically use the correct version
```

### Common Commands

```bash
cd web

# Install dependencies
pnpm install

# Development server
pnpm dev

# Build for production
pnpm build

# Preview production build
pnpm preview

# Linting and type checking
pnpm lint
pnpm typecheck
```

### ❌ Don't Use

```bash
# NEVER use these for this project:
npm install                   # ❌ Use: pnpm install
yarn install                  # ❌ Use: pnpm install
npm run dev                   # ❌ Use: pnpm dev
```

### Why `pnpm`?

- **Efficient**: Shared package store saves disk space
- **Fast**: Faster than npm/yarn
- **Strict**: Better at preventing phantom dependencies
- **Workspace**: Native monorepo support

## Quick Reference Table

| Task | Backend (api/) | Frontend (web/) |
|------|----------------|-----------------|
| Install dependencies | `uv pip install -r requirements.txt` | `pnpm install` |
| Run dev server | `uv run uvicorn app.main:app --reload` | `pnpm dev` |
| Run scripts | `uv run python script.py` | `pnpm run script` |
| Add package | Edit `requirements.txt` then `uv pip install` | `pnpm add package-name` |
| Quick start | `./run.sh` | `pnpm dev` |

## CI/CD Configuration

### GitHub Actions Example

```yaml
name: Test

on: [push, pull_request]

jobs:
  backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      # Install uv
      - name: Install uv
        run: curl -LsSf https://astral.sh/uv/install.sh | sh
      
      - name: Install dependencies
        run: |
          cd api
          uv pip install -r requirements.txt
      
      - name: Run tests
        run: |
          cd api
          uv run pytest

  frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      # pnpm setup
      - uses: pnpm/action-setup@v4
        with:
          version: 10.28.1
      
      - uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: 'pnpm'
          cache-dependency-path: web/pnpm-lock.yaml
      
      - name: Install dependencies
        run: |
          cd web
          pnpm install
      
      - name: Build
        run: |
          cd web
          pnpm build
```

## Troubleshooting

### Backend Issues

**Problem**: `Command 'python' not found` or module errors
```bash
# Solution: Always use uv run
uv run python script.py
```

**Problem**: Dependency conflicts
```bash
# Solution: Let uv resolve dependencies
uv pip install -r requirements.txt
```

**Problem**: Wrong Python version
```bash
# Solution: uv automatically uses the correct Python version
# specified in your project settings
```

### Frontend Issues

**Problem**: `ERR_PNPM_NO_MATCHING_VERSION`
```bash
# Solution: Ensure using pnpm, not npm/yarn
pnpm install
```

**Problem**: Package not found
```bash
# Solution: Clear cache and reinstall
rm -rf node_modules web/node_modules
pnpm install
```

**Problem**: Workspace issues
```bash
# Solution: Install from root with workspace awareness
cd web
pnpm install
```

## Additional Resources

- **uv Documentation**: https://github.com/astral-sh/uv
- **pnpm Documentation**: https://pnpm.io/
- **Project Structure**: See `.github/copilot-instructions.md`
- **Migrations Guide**: See `api/docs/MIGRATIONS.md`
