#!/bin/bash

# Management System API Startup Script

echo "🚀 Starting Management System API..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  No .env file found. Creating from .env.example..."
    cp .env.example .env
    echo "✅ Created .env file. Please update it with your configuration."
fi

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ Error: uv is not installed"
    echo "📖 Install uv: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# Install dependencies
echo "📥 Installing dependencies with uv..."
uv pip install -r requirements.txt

# Check if database exists and has migrations applied
if [ ! -f "pdf_services.db" ] || ! uv run alembic current &>/dev/null; then
    echo "🗄️  Initializing database with migrations..."
    uv run python scripts/init_db_with_migrations.py
else
    echo "✅ Database already initialized"
    echo "ℹ️  Run 'uv run python scripts/migrate.py check' to verify migration status"
fi

# Start server
echo "✨ Starting server..."
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
