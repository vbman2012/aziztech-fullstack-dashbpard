export enum LogLevel {
  DEBUG = 'debug',
  INFO = 'info',
  WARN = 'warn',
  ERROR = 'error',
  FATAL = 'fatal'
}

export interface LogEntry {
  level: LogLevel
  message: string
  timestamp: string
  context?: Record<string, unknown>
  error?: {
    name: string
    message: string
    stack?: string
  }
  user?: {
    id?: number
    username?: string
    email?: string
  }
  route?: {
    path: string
    query?: Record<string, unknown>
  }
  userAgent?: string
  url?: string
}

class Logger {
  private logs: LogEntry[] = []
  private maxLogsInMemory = 100
  private isDevelopment = process.env.NODE_ENV === 'development'

  private createLogEntry(
    level: LogLevel,
    message: string,
    context?: Record<string, unknown>,
    error?: Error
  ): LogEntry {
    const entry: LogEntry = {
      level,
      message,
      timestamp: new Date().toISOString(),
      context,
      url: typeof window !== 'undefined' ? window.location.href : undefined,
      userAgent: typeof navigator !== 'undefined' ? navigator.userAgent : undefined
    }

    if (error) {
      entry.error = {
        name: error.name,
        message: error.message,
        stack: error.stack
      }
    }

    return entry
  }

  private formatConsoleMessage(entry: LogEntry): string {
    let message = `[${entry.level.toUpperCase()}] ${entry.timestamp} - ${entry.message}`

    if (entry.context) {
      message += `\nContext: ${JSON.stringify(entry.context, null, 2)}`
    }

    if (entry.error) {
      message += `\nError: ${entry.error.name} - ${entry.error.message}`
      if (entry.error.stack) {
        message += `\nStack: ${entry.error.stack}`
      }
    }

    return message
  }

  private storeLog(entry: LogEntry): void {
    this.logs.push(entry)

    // Keep only the last N logs in memory
    if (this.logs.length > this.maxLogsInMemory) {
      this.logs.shift()
    }

    // Store in localStorage for persistence
    if (typeof window !== 'undefined') {
      try {
        const storedLogs = JSON.parse(localStorage.getItem('app_logs') || '[]')
        storedLogs.push(entry)

        // Keep only last 50 logs in localStorage
        if (storedLogs.length > 50) {
          storedLogs.shift()
        }

        localStorage.setItem('app_logs', JSON.stringify(storedLogs))
      } catch (e) {
        console.error('Failed to store log in localStorage', e)
      }
    }
  }

  private async sendToServer(entry: LogEntry): Promise<void> {
    // Only send errors and fatal logs to server in production
    if (!this.isDevelopment && (entry.level === LogLevel.ERROR || entry.level === LogLevel.FATAL)) {
      try {
        await fetch('/api/logs', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(entry)
        })
      } catch (error) {
        console.error('Failed to send log to server', error)
      }
    }
  }

  private log(
    level: LogLevel,
    message: string,
    context?: Record<string, any>,
    error?: Error
  ): void {
    const entry = this.createLogEntry(level, message, context, error)

    // Store log
    this.storeLog(entry)

    // Console output in development
    if (this.isDevelopment) {
      const formattedMessage = this.formatConsoleMessage(entry)

      switch (level) {
        case LogLevel.DEBUG:
        case LogLevel.INFO:
          // eslint-disable-next-line no-console
          console.log(formattedMessage)
          break
        case LogLevel.WARN:
          console.warn(formattedMessage)
          break
        case LogLevel.ERROR:
        case LogLevel.FATAL:
          console.error(formattedMessage)
          break
      }
    }

    // Send to server asynchronously
    this.sendToServer(entry)
  }

  debug(message: string, context?: Record<string, unknown>): void {
    this.log(LogLevel.DEBUG, message, context)
  }

  info(message: string, context?: Record<string, unknown>): void {
    this.log(LogLevel.INFO, message, context)
  }

  warn(message: string, context?: Record<string, unknown>): void {
    this.log(LogLevel.WARN, message, context)
  }

  error(message: string, error?: Error, context?: Record<string, unknown>): void {
    this.log(LogLevel.ERROR, message, context, error)
  }

  fatal(message: string, error?: Error, context?: Record<string, unknown>): void {
    this.log(LogLevel.FATAL, message, context, error)
  }

  // Get all logs from memory
  getLogs(): LogEntry[] {
    return [...this.logs]
  }

  // Get logs from localStorage
  getStoredLogs(): LogEntry[] {
    if (typeof window === 'undefined') {
      return []
    }

    try {
      return JSON.parse(localStorage.getItem('app_logs') || '[]')
    } catch {
      return []
    }
  }

  // Clear all logs
  clearLogs(): void {
    this.logs = []
    if (typeof window !== 'undefined') {
      localStorage.removeItem('app_logs')
    }
  }

  // Export logs as JSON
  exportLogs(): string {
    const allLogs = [...this.logs, ...this.getStoredLogs()]
    return JSON.stringify(allLogs, null, 2)
  }
}

// Create singleton instance
export const logger = new Logger()

// Make logger available globally for debugging
if (typeof window !== 'undefined') {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  ;(window as any).__logger = logger
}
