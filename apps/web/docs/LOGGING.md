# Logging System Documentation

## Overview

A comprehensive logging system for catching bugs and errors in the Nuxt web application. The system provides multiple log levels, automatic error tracking, client-side storage, and server-side reporting.

## Features

- **Multiple Log Levels**: DEBUG, INFO, WARN, ERROR, FATAL
- **Automatic Error Tracking**: Global error handlers for Vue errors, unhandled promises, and global errors
- **Client-Side Storage**: Logs stored in localStorage for persistence
- **Server-Side Reporting**: Errors automatically sent to backend (production only)
- **API Call Logging**: All API requests and responses logged with details
- **Authentication Logging**: Login, logout, and user operations tracked
- **Logs Viewer UI**: Dashboard page for viewing, filtering, and exporting logs
- **Context Enrichment**: Logs include route, user, timestamp, and error stack traces
- **Development vs Production**: Verbose console output in dev, minimal in production

## Components

### 1. Logger Utility (`app/utils/logger.ts`)

Core logging service with the following methods:

```typescript
import { logger } from '~/utils/logger'

// Log levels
logger.debug('Debug message', { key: 'value' })
logger.info('Info message', { key: 'value' })
logger.warn('Warning message', { key: 'value' })
logger.error('Error message', error, { key: 'value' })
logger.fatal('Fatal error', error, { key: 'value' })

// Utility methods
logger.getLogs() // Get logs from memory
logger.getStoredLogs() // Get logs from localStorage
logger.clearLogs() // Clear all logs
logger.exportLogs() // Export logs as JSON
```

### 2. Logger Plugin (`app/plugins/logger.client.ts`)

Automatic error tracking that captures:

- **Vue Component Errors**: Errors in Vue components during rendering
- **Unhandled Promise Rejections**: Async errors not caught by try/catch
- **Global JavaScript Errors**: Window-level errors
- **Page Navigation**: Debug logs for route changes

The plugin makes the logger available globally via `$logger` in components.

### 3. API Logging (`app/composables/useApi.ts`)

Integrated into API client to log:

- **Request Details**: URL, method, authentication status
- **Response Details**: Status code, success/failure
- **Error Details**: Full error context including response data
- **Token Refresh**: Logs token refresh attempts and results

### 4. Authentication Logging (`app/composables/useAuth.ts`)

Tracks authentication operations:

- **Login Attempts**: Success/failure with username
- **Registration**: New user signups
- **Logout**: User logout events
- **Token Refresh**: Automatic token refresh operations
- **User Profile Fetching**: Loading user data

### 5. Logs Viewer (`app/pages/dashboard/logs.vue`)

Dashboard page for log management:

- **Stats Dashboard**: Total logs, error count, warning count, etc.
- **Level Filtering**: Filter by DEBUG, INFO, WARN, ERROR, FATAL
- **Detailed View**: Expandable context, error stack traces, route info
- **Export**: Download logs as JSON file
- **Clear**: Remove all stored logs

## Usage Examples

### In Components

```vue
<script setup lang="ts">
const { $logger } = useNuxtApp()

const handleAction = async () => {
  try {
    $logger.info('Starting action')
    await someOperation()
    $logger.info('Action completed successfully')
  } catch (error) {
    $logger.error('Action failed', error, { context: 'additional info' })
  }
}
</script>
```

### In Composables

```typescript
import { logger } from '~/utils/logger'

export const useCustomComposable = () => {
  const doSomething = async () => {
    logger.debug('doSomething called')
    try {
      // your logic
      logger.info('Operation successful')
    } catch (error) {
      logger.error('Operation failed', error)
      throw error
    }
  }

  return { doSomething }
}
```

### Debug Console Access

The logger is available globally in the browser console:

```javascript
// In browser console
__logger.getLogs() // View all logs
__logger.getStoredLogs() // View localStorage logs
__logger.clearLogs() // Clear all logs
__logger.exportLogs() // Export as JSON
```

## Log Entry Structure

Each log entry contains:

```typescript
{
  level: 'error',                          // Log level
  message: 'Error message',                // Main message
  timestamp: '2026-01-29T12:00:00.000Z',  // ISO timestamp
  context: { key: 'value' },              // Custom context
  error: {                                 // Error details (if applicable)
    name: 'TypeError',
    message: 'Cannot read property...',
    stack: 'Error: ...\n  at ...'
  },
  user: {                                  // User info (if available)
    id: 1,
    username: 'admin',
    email: 'admin@example.com'
  },
  route: {                                 // Route info
    path: '/dashboard/users',
    query: { page: '1' }
  },
  userAgent: 'Mozilla/5.0...',            // Browser info
  url: 'http://localhost:3000/dashboard'  // Full URL
}
```

## Storage

### In-Memory Storage

- Keeps last 100 logs in memory for quick access
- Cleared on page refresh

### LocalStorage

- Persists last 50 logs across sessions
- Key: `app_logs`
- Survives page reloads

### Server-Side (Production Only)

- Errors and Fatal logs sent to `/api/logs` endpoint
- Automatic retry logic not implemented (fire-and-forget)
- Only in production mode (`import.meta.env.PROD`)

## Best Practices

1. **Use Appropriate Log Levels**:
   - `DEBUG`: Development debugging info
   - `INFO`: Normal operations (login, logout, etc.)
   - `WARN`: Warning conditions that should be reviewed
   - `ERROR`: Errors that prevented operation completion
   - `FATAL`: Critical errors requiring immediate attention

2. **Include Context**:

   ```typescript
   logger.error('Failed to load user', error, {
     userId: user.id,
     attemptedAt: new Date(),
     previousState: 'loading'
   })
   ```

3. **Don't Log Sensitive Data**:
   - Avoid passwords, tokens, credit cards
   - Sanitize user input before logging
   - Consider GDPR/privacy requirements

4. **Performance**:
   - Logs are asynchronous (non-blocking)
   - Minimal performance impact in production
   - Use DEBUG level sparingly in production

## Backend Integration

To receive logs on the backend, create an endpoint:

```python
# apps/api/app/routers/logs.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(prefix="/logs", tags=["logs"])

class LogEntry(BaseModel):
    level: str
    message: str
    timestamp: str
    context: dict | None = None
    error: dict | None = None
    user: dict | None = None
    route: dict | None = None
    userAgent: str | None = None
    url: str | None = None

@router.post("/")
async def create_log(log: LogEntry):
    # Store log in database or send to monitoring service
    # (e.g., Sentry, DataDog, CloudWatch, etc.)

    # For now, just print to console
    print(f"[{log.level.upper()}] {log.message}")
    if log.error:
        print(f"Error: {log.error['message']}")

    return {"status": "ok"}
```

Then register the router in `app/main.py`:

```python
from app.routers import logs

app.include_router(logs.router, prefix="/api/v1")
```

## Monitoring Integration

For production environments, integrate with monitoring services:

### Sentry

```typescript
// In logger.ts, modify sendToServer method
import * as Sentry from '@sentry/nuxt'

Sentry.captureException(error, {
  level: entry.level,
  extra: entry.context
})
```

### DataDog

```typescript
import { datadogLogs } from '@datadog/browser-logs'

datadogLogs.logger.error(entry.message, entry.context)
```

## Viewing Logs

Navigate to `/dashboard/logs` in your application to:

1. View all captured logs
2. Filter by log level
3. See error stack traces
4. Export logs for analysis
5. Clear old logs

## Future Enhancements

- [ ] Log aggregation and search
- [ ] Real-time log streaming
- [ ] Email alerts for critical errors
- [ ] Integration with monitoring services (Sentry, DataDog)
- [ ] Log retention policies
- [ ] User action replay
- [ ] Performance metrics logging
- [ ] Network request waterfall
- [ ] Memory usage tracking

## Troubleshooting

### Logs Not Appearing

- Check browser console for JavaScript errors
- Verify localStorage is enabled
- Check if plugin is registered (should be automatic)

### Server Logs Not Sending

- Verify `/api/logs` endpoint exists
- Check CORS configuration
- Review network tab in browser DevTools

### Performance Issues

- Reduce debug logging in production
- Implement log sampling for high-traffic apps
- Consider batching logs before sending to server
