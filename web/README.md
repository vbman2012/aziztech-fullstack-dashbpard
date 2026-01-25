# PDF Services - Frontend Dashboard

Advanced Nuxt 4 dashboard application with authentication, user management, and role-based access control.

## 🚀 Features

- ✅ **Authentication System**
  - JWT-based authentication
  - Login/Register pages
  - Automatic token refresh
  - Protected routes with middleware
  - Session management

- ✅ **User Management**
  - Complete CRUD operations
  - User list with search and filters
  - Individual user detail pages
  - Status management (active/inactive)
  - Permission viewing

- ✅ **Dashboard Layout**
  - Responsive sidebar navigation
  - User menu with profile dropdown
  - Mobile-optimized design
  - Dark mode support

- ✅ **Type Safety**
  - Full TypeScript support
  - Type-safe API calls
  - Auto-generated types from backend schemas

## 🛠️ Tech Stack

- **Framework**: Nuxt 4.2.2
- **UI Library**: Nuxt UI 4.x
- **Styling**: Tailwind CSS 4.1.18
- **Icons**: Iconify (Lucide icons)
- **Package Manager**: pnpm 10.28.1
- **TypeScript**: Full type safety

## 📁 Project Structure

```
web/
├── app/
│   ├── composables/          # Reusable composition functions
│   │   ├── useApi.ts         # API client with auth
│   │   └── useAuth.ts        # Authentication state
│   ├── layouts/              # Layout components
│   │   └── dashboard.vue     # Main dashboard layout
│   ├── middleware/           # Route middleware
│   │   └── auth.ts           # Authentication guard
│   ├── pages/                # File-based routing
│   │   ├── index.vue         # Landing page
│   │   ├── login.vue         # Login page
│   │   ├── register.vue      # Registration page
│   │   └── dashboard/        # Dashboard pages
│   │       ├── index.vue     # Dashboard home
│   │       ├── users/        # User management
│   │       │   ├── index.vue # Users list
│   │       │   └── [id].vue  # User detail
│   │       ├── roles/
│   │       │   └── index.vue # Roles management
│   │       └── settings/
│   │           └── index.vue # Settings
│   ├── types/                # TypeScript definitions
│   │   └── api.ts            # API types
│   └── components/           # Vue components
│       ├── AppLogo.vue
│       └── TemplateMenu.vue
├── nuxt.config.ts            # Nuxt configuration
├── package.json              # Dependencies
└── pnpm-lock.yaml           # Lock file
```

## 🚦 Getting Started

### Prerequisites

- Node.js 20+ installed
- pnpm 10.28.1 (enforced)
- Backend API running at http://localhost:8000

### Installation

```bash
cd web

# Install dependencies (MUST use pnpm)
pnpm install
```

### Development

```bash
# Start development server
pnpm dev

# The app will run at http://localhost:3000
```

### Build

```bash
# Build for production
pnpm build

# Preview production build
pnpm preview
```

### Code Quality

```bash
# Run ESLint
pnpm lint

# Type checking
pnpm typecheck
```

## 🔐 Authentication Flow

### Login Process

1. User enters credentials on `/login`
2. `useAuth().login()` sends request to `/api/v1/auth/login`
3. Backend returns JWT tokens (access + refresh)
4. Tokens stored in cookies
5. User profile fetched from `/api/v1/auth/me`
6. Redirect to `/dashboard`

### Token Management

- **Access Token**: Stored in cookie, expires in 30 minutes
- **Refresh Token**: Stored in cookie, expires in 7 days
- **Auto-Refresh**: Automatic token refresh on 401 errors
- **Logout**: Clears cookies and redirects to login

### Protected Routes

All `/dashboard/*` routes are protected by the `auth` middleware:

```typescript
definePageMeta({
  middleware: 'auth',
  layout: 'dashboard'
})
```

## 📡 API Integration

### useApi Composable

```typescript
const { apiFetch, useApiFetch } = useApi()

// Fetch with $fetch
const data = await apiFetch('/users')

// Composable-friendly fetch
const { data, pending, refresh } = await useApiFetch('/users')
```

### useAuth Composable

```typescript
const {
  user,              // Current user
  isAuthenticated,   // Auth status
  isLoading,         // Loading state
  isAdmin,           // Admin check
  login,             // Login function
  register,          // Register function
  logout,            // Logout function
  fetchUser,         // Refresh user
  hasPermission      // Permission check
} = useAuth()
```

## 🎨 UI Components

All components from **Nuxt UI 4** are auto-imported:

### Common Components

- `UButton` - Buttons with variants
- `UCard` - Content containers
- `UInput` - Form inputs
- `UTable` - Data tables
- `UBadge` - Status badges
- `UAlert` - Alert messages
- `UModal` - Modal dialogs
- `UDropdown` - Dropdown menus
- `UAvatar` - User avatars
- `UToggle` - Toggle switches
- `USkeleton` - Loading skeletons

### Example Usage

```vue
<UButton
  icon="i-lucide-user-plus"
  @click="createUser"
>
  Create User
</UButton>

<UCard>
  <template #header>
    <h2>Card Title</h2>
  </template>
  Content here
</UCard>
```

## 🌐 Environment Variables

Create `.env` file:

```bash
# API Base URL
NUXT_PUBLIC_API_BASE=http://localhost:8000/api/v1
```

Access in code:

```typescript
const config = useRuntimeConfig()
const apiBase = config.public.apiBase
```

## 📄 Available Pages

### Public Pages

- `/` - Landing page
- `/login` - User login
- `/register` - User registration

### Protected Pages (requires auth)

- `/dashboard` - Dashboard home with stats
- `/dashboard/users` - User list with CRUD
- `/dashboard/users/[id]` - User detail/edit
- `/dashboard/roles` - Role management (coming soon)
- `/dashboard/settings` - Settings (coming soon)

## 🔒 Default Test Account

Use these credentials to test:

- **Email**: `admin@pdfservices.com`
- **Password**: `Admin@2026!`

## 🎯 Key Features Implemented

### Dashboard Home (`/dashboard`)

- Stats cards (users, roles, permissions)
- Recent users list
- Quick action buttons
- Responsive grid layout

### User Management (`/dashboard/users`)

- Paginated user table
- Search functionality
- Status filtering
- Create new user modal
- Edit/Delete operations
- User activation toggle
- Bulk actions support

### User Detail (`/dashboard/users/[id]`)

- Full user profile view
- Inline editing
- Status management
- Action sidebar
- Delete confirmation

### Authentication

- Secure login with validation
- Registration with password confirmation
- Auto-redirect after login
- Protected route middleware
- Session persistence

## 🔧 Configuration

### Nuxt Config

Key configurations in `nuxt.config.ts`:

```typescript
{
  modules: ['@nuxt/ui', '@nuxt/eslint'],
  
  runtimeConfig: {
    public: {
      apiBase: 'http://localhost:8000/api/v1'
    }
  },

  eslint: {
    config: {
      stylistic: {
        commaDangle: 'never',
        braceStyle: '1tbs'
      }
    }
  }
}
```

## 📝 Code Conventions

### Vue Components

- Use `<script setup>` syntax
- Composition API only
- Auto-imports enabled
- TypeScript strict mode

### Naming

- Components: PascalCase (`UserTable.vue`)
- Composables: camelCase with `use` prefix (`useAuth.ts`)
- Types: PascalCase with descriptive names (`UserResponse`)

### File Organization

- One component per file
- Co-locate related files
- Use barrel exports for types

## 🐛 Troubleshooting

### Issue: "Cannot find module"

```bash
# Clear node_modules and reinstall
rm -rf node_modules
pnpm install
```

### Issue: "API connection refused"

- Ensure backend is running: `cd ../api && uv run uvicorn app.main:app --reload`
- Check `NUXT_PUBLIC_API_BASE` in `.env`

### Issue: "Authentication errors"

- Clear browser cookies
- Check token expiration
- Verify backend SECRET_KEY matches

### Issue: "Type errors"

```bash
# Regenerate types
pnpm typecheck
```

## 📦 Package Management

**⚠️ IMPORTANT**: This project uses **pnpm** exclusively.

```bash
# ✅ Correct
pnpm install
pnpm add package-name
pnpm dev

# ❌ Never use
npm install
yarn install
```

## 🚀 Deployment

### Build for Production

```bash
pnpm build
```

### Environment Variables for Production

```bash
NUXT_PUBLIC_API_BASE=https://api.yourdomain.com/api/v1
```

### Deploy Options

- **Vercel**: `vercel deploy`
- **Netlify**: `netlify deploy`
- **Static**: Use `.output/public` folder
- **SSR**: Deploy `.output/server`

## 🔜 Coming Soon

- [ ] Role management UI
- [ ] Permission matrix editor
- [ ] User bulk operations
- [ ] Advanced filtering
- [ ] Export functionality
- [ ] Activity logs
- [ ] Email notifications
- [ ] Two-factor authentication
- [ ] Password reset flow
- [ ] Profile settings page

## 📚 Resources

- [Nuxt 4 Documentation](https://nuxt.com)
- [Nuxt UI Documentation](https://ui.nuxt.com)
- [Tailwind CSS](https://tailwindcss.com)
- [Lucide Icons](https://lucide.dev)

## 🤝 Contributing

When contributing:

1. Follow existing code style
2. Use TypeScript strictly
3. Test authentication flows
4. Ensure mobile responsiveness
5. Update this README if needed

---

**Built with** ❤️ **using Nuxt 4 + Nuxt UI**
