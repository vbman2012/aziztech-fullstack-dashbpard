#!/bin/bash

# Enhanced database migration script for development and production

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if alembic is installed
if ! uv run alembic --version &> /dev/null; then
    print_error "Alembic is not installed. Install it with: uv pip install alembic"
    exit 1
fi

# Main menu
show_menu() {
    echo ""
    echo "==================================="
    echo "   Database Migration Manager"
    echo "==================================="
    echo "1. Create new migration (manual)"
    echo "2. Create new migration (auto-generate)"
    echo "3. Apply all migrations (upgrade)"
    echo "4. Rollback last migration"
    echo "5. Show current migration"
    echo "6. Show migration history"
    echo "7. Check migration status"
    echo "8. Initialize database (with data)"
    echo "9. Reset database (⚠️  DANGER)"
    echo "0. Exit"
    echo "==================================="
    echo -n "Enter your choice: "
}

create_migration() {
    echo -n "Enter migration message: "
    read message
    
    if [ -z "$message" ]; then
        print_error "Message cannot be empty"
        return 1
    fi
    
    print_info "Creating migration: $message"
    uv run alembic revision -m "$message"
    print_success "Migration created"
}

create_auto_migration() {
    echo -n "Enter migration message: "
    read message
    
    if [ -z "$message" ]; then
        print_error "Message cannot be empty"
        return 1
    fi
    
    print_info "Auto-generating migration: $message"
    uv run alembic revision --autogenerate -m "$message"
    print_success "Migration created"
    print_warning "Please review the generated migration before applying!"
}

apply_migrations() {
    print_info "Checking current database state..."
    uv run alembic current
    
    echo ""
    print_warning "This will apply all pending migrations to the database"
    echo -n "Continue? (y/n): "
    read confirm
    
    if [ "$confirm" != "y" ]; then
        print_info "Migration cancelled"
        return 1
    fi
    
    print_info "Applying migrations..."
    uv run alembic upgrade head
    print_success "Database upgraded to latest version"
}

rollback_migration() {
    print_info "Current migration:"
    uv run alembic current
    
    echo ""
    print_warning "This will rollback the last migration"
    echo -n "Continue? (y/n): "
    read confirm
    
    if [ "$confirm" != "y" ]; then
        print_info "Rollback cancelled"
        return 1
    fi
    
    print_info "Rolling back..."
    uv run alembic downgrade -1
    print_success "Migration rolled back"
}

show_current() {
    print_info "Current migration version:"
    uv run alembic current
}

show_history() {
    print_info "Migration history:"
    uv run alembic history --verbose
}

check_status() {
    print_info "Checking migration status..."
    
    current=$(uv run alembic current 2>&1)
    heads=$(uv run alembic heads 2>&1)
    
    echo ""
    echo "Current: $current"
    echo "Latest:  $heads"
    
    if [ "$current" == "$heads" ]; then
        print_success "Database is up to date"
    else
        print_warning "Database has pending migrations"
    fi
}

init_database() {
    print_warning "This will initialize the database with tables and default data"
    echo -n "Continue? (y/n): "
    read confirm
    
    if [ "$confirm" != "y" ]; then
        print_info "Initialization cancelled"
        return 1
    fi
    
    print_info "Initializing database..."
    uv run python scripts/init_db_with_migrations.py
    print_success "Database initialized"
}

reset_database() {
    print_error "⚠️  DANGER: This will DELETE ALL DATA and reset the database!"
    echo -n "Type 'RESET' to confirm: "
    read confirm
    
    if [ "$confirm" != "RESET" ]; then
        print_info "Reset cancelled"
        return 1
    fi
    
    print_info "Rolling back all migrations..."
    uv run alembic downgrade base
    
    print_info "Applying migrations..."
    uv run alembic upgrade head
    
    print_info "Initializing default data..."
    uv run python scripts/init_db_with_migrations.py
    
    print_success "Database reset complete"
}

# Main loop
while true; do
    show_menu
    read choice
    
    case $choice in
        1) create_migration ;;
        2) create_auto_migration ;;
        3) apply_migrations ;;
        4) rollback_migration ;;
        5) show_current ;;
        6) show_history ;;
        7) check_status ;;
        8) init_database ;;
        9) reset_database ;;
        0) 
            print_info "Goodbye!"
            exit 0
            ;;
        *)
            print_error "Invalid choice"
            ;;
    esac
    
    echo ""
    echo -n "Press Enter to continue..."
    read
done
