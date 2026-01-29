# AI Agent Development Rules - PDF Services Management System

## Project Architecture

### Tech Stack

- **Frontend**: Nuxt 4.2 + Nuxt UI v4 + Tailwind CSS 4
- **Backend**: Python 3.12 + FastAPI + SQLAlchemy
- **Package Managers**:
  - Frontend: `pnpm@10.28.1` (ONLY - never npm/yarn)
  - Backend: `uv` (ONLY - never pip/venv)

### Workspace Structure

```
/apps
  /api - FastAPI backend service
  /web - Nuxt 4 dashboard application
/packages
  /eslint-config - Shared ESLint configurations
  /types - Shared TypeScript types
  /typescript-config - Shared TypeScript configurations
  /utils - Shared utility functions
```

## Frontend Development Rules (apps/web)

### 1. Component & UI Framework

- **ALWAYS** use Nuxt UI components (UButton, UInput, UCard, UModal, etc.)
- Components are **auto-imported** - never manually import them
- Use Iconify icons with format: `i-lucide-*` or `i-simple-icons-*`
- Use `<script setup>` composition API for all components

### 2. Styling & CSS

- **Tailwind CSS 4 ONLY** - no custom CSS files
- Use Tailwind utility classes for styling
- For dynamic classes, use Tailwind's arbitrary values: `[&>input]:ps-12`
- Dark mode support: use `dark:` prefix for dark mode variants
- RTL support: use `start`/`end` instead of `left`/`right`

### 3. Type Safety

- **ALWAYS** use TypeScript with proper types
- Import types from `~/types/` directory
- Use `as const` for literal type assertions
- Valid UBadge colors: 'primary' | 'secondary' | 'success' | 'info' | 'warning' | 'error' | 'neutral'
- Valid UButton variants: 'solid' | 'outline' | 'soft' | 'ghost' | 'link'

### 4. API Integration

- Use `useApi()` composable for all API calls
- Never hardcode API URLs
- API base URL from runtime config: `config.public.apiBase`
- Use `useApiFetch()` for server-side data fetching
- Use `apiFetch()` for client-side requests

### 5. State Management

- Use Vue 3 composition API with `ref()` and `reactive()`
- Persist important state in localStorage
- Use `computed()` for derived state
- Watch state changes with `watch()` or `watchEffect()`

### 6. Forms & Validation

- Use native HTML5 validation attributes (`required`, `type="email"`)
- Display validation errors inline near inputs
- Disable form inputs during submission
- Provide clear feedback with toast notifications

### 7. Modals & Dialogs

- Use `v-if` + `v-model` for modals: `v-if="showModal" v-model="showModal"`
- Set `:prevent-close="loading"` to prevent accidental closure
- Always include close button with icon `i-lucide-x`
- Use `fullscreen` prop for centered dialog appearance
- Don't use invalid `:ui` properties - use Tailwind classes directly

### 8. Internationalization (i18n)

- **ALWAYS** use `{{ $t('key.path') }}` for static text
- Update both `en.json` and `ar.json` translation files
- Support RTL for Arabic with direction-aware CSS

### 9. DataTable Component

- Use custom `DataTable` component from `components/DataTable/`
- Define columns with proper types: `DataTableColumn<T>[]`
- Define actions: `DataTableAction<T>[]`
- Define bulk actions: `DataTableBulkAction<T>[]`
- Use `row-key` prop for unique identification
- Set `:prevent-import-modal="true"` to hide import modal

### 10. Routing & Navigation

- Use `navigateTo()` for programmatic navigation
- File-based routing in `pages/` directory
- Use `definePageMeta()` for middleware and layout
- Middleware: `auth` for protected routes

## Backend Development Rules (apps/api)

### 1. Project Structure

```
app/
  core/ - Configuration, security, settings
  db/ - Database connection, models
  models/ - SQLAlchemy ORM models
  schemas/ - Pydantic validation schemas
  services/ - Business logic layer
  routers/ - API route handlers
  dependencies.py - Dependency injection
  main.py - FastAPI app initialization
```

### 2. Code Organization

- **Routers**: HTTP concerns only
- **Services**: Business logic (separate from routes)
- **Schemas**: Pydantic models for request/response validation
- **Models**: SQLAlchemy ORM models for database

### 3. API Conventions

- Use `/api/v1/` prefix for all routes
- Group endpoints by resource
- Use proper HTTP methods (GET, POST, PUT, PATCH, DELETE)
- Always specify `response_model` for type safety
- Use dependency injection for database sessions

### 4. Package Management

- **ONLY** use `uv` for Python dependencies
- Commands: `uv pip install`, `uv run python`, `uv run alembic`
- Never use `pip`, `venv`, or `virtualenv` directly

### 5. Database & Migrations

- Use Alembic for migrations
- Run migrations: `uv run alembic upgrade head`
- Auto-generate: `uv run alembic revision --autogenerate -m "message"`

### 6. CORS Configuration

- Whitelist Nuxt app origins (dev + prod)
- Configure in `app/main.py`
- Update `settings.ALLOWED_ORIGINS`

## Common Pitfalls & Mistakes to Avoid

### Frontend

❌ **DON'T**: Use npm or yarn  
✅ **DO**: Use pnpm only

❌ **DON'T**: Manually import Nuxt UI components  
✅ **DO**: They're auto-imported

❌ **DON'T**: Use invalid `:ui` prop properties  
✅ **DO**: Use Tailwind classes directly on components

❌ **DON'T**: Use string colors like 'blue' for UBadge  
✅ **DO**: Use valid types: 'primary', 'success', 'warning', etc.

❌ **DON'T**: Use `v-model` alone for modals  
✅ **DO**: Use `v-if` + `v-model` together

❌ **DON'T**: Hardcode API URLs  
✅ **DO**: Use `useApi()` composable

### Backend

❌ **DON'T**: Use pip or venv  
✅ **DO**: Use uv only

❌ **DON'T**: Mix sync and async code  
✅ **DO**: Use `async def` for all route handlers

❌ **DON'T**: Put business logic in routers  
✅ **DO**: Keep it in service layer

## Layout & Sidebar Rules

### Sidebar Component (dashboard.vue)

- Sidebar is full-height, fixed position (z-50)
- Header adjusts margin-left based on sidebar state
- Sidebar width: 256px expanded, 80px collapsed
- State persisted in localStorage
- Mobile: overlay sidebar with backdrop

### Navigation Groups

- Groups are collapsible/expandable
- Each group has custom color, size, font
- Colors: 'primary', 'secondary', 'success', 'warning'
- Groups persist expanded state in localStorage
- When collapsed, show dividers instead of labels

### Footer

- Fixed to bottom with `flex-shrink-0`
- Contains help, documentation, user info
- Tooltips shown when sidebar is collapsed

## Development Workflow

### Starting Development

```bash
# Frontend
cd apps/web
pnpm dev

# Backend
cd apps/api
uv run uvicorn app.main:app --reload
```

### Common Commands

```bash
# Install dependencies
pnpm install                    # Frontend
uv pip install -r requirements.txt  # Backend

# Run tests
pnpm test                       # Frontend
uv run pytest                   # Backend

# Build
pnpm build                      # Frontend
```

## Code Quality Standards

1. **Type Safety**: Always use TypeScript/Python type hints
2. **Error Handling**: Proper try-catch with user feedback
3. **Loading States**: Show loading indicators during async operations
4. **Accessibility**: Use semantic HTML and ARIA labels
5. **Responsive Design**: Mobile-first approach with Tailwind breakpoints
6. **Code Reusability**: Extract common logic into composables/services
7. **Clean Code**: Small functions, clear naming, proper separation of concerns

## ESLint & Formatting

- ESLint config: `@nuxt/eslint`
- No trailing commas: `commaDangle: 'never'`
- Brace style: One True Brace Style (`1tbs`)
- Auto-fix on save recommended

## Security Best Practices

1. Never hardcode secrets or credentials
2. Use environment variables for sensitive data
3. Validate all user inputs with Pydantic/HTML5
4. Implement proper authentication checks
5. Use HTTPS in production
6. Sanitize file uploads
7. Implement rate limiting

## Performance Optimization

1. Use server-side rendering (SSR) where appropriate
2. Lazy load components with `defineAsyncComponent()`
3. Optimize images with Nuxt Image
4. Use pagination for large datasets
5. Implement caching strategies
6. Minimize API calls with proper state management

## When User Asks for Help

1. **Read existing code first** - understand the current implementation
2. **Follow established patterns** - don't introduce new patterns unnecessarily
3. **Maintain consistency** - use existing component styles and structures
4. **Update translations** - add to both en.json and ar.json
5. **Test thoroughly** - verify changes work in both light/dark modes and RTL
6. **Consider edge cases** - loading states, error states, empty states
7. **Optimize for UX** - smooth transitions, clear feedback, intuitive flows

## Documentation

- Keep README files updated
- Document complex business logic
- Add JSDoc comments for utilities
- Update API documentation in FastAPI (auto-generated)
- Maintain this AI_RULES.md file
