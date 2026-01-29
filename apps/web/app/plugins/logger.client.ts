import { logger } from '~/utils/logger'

export default defineNuxtPlugin((nuxtApp) => {
  // Global error handler
  nuxtApp.hook('vue:error', (error, instance, info) => {
    logger.error('Vue Error', error as Error, {
      componentName: instance?.$options?.name || 'Unknown',
      info,
      props: instance?.$props
    })
  })

  // Global unhandled promise rejection handler
  if (typeof window !== 'undefined') {
    window.addEventListener('unhandledrejection', (event) => {
      logger.error(
        'Unhandled Promise Rejection',
        event.reason instanceof Error ? event.reason : new Error(String(event.reason)),
        {
          promise: event.promise
        }
      )
    })

    // Global error handler
    window.addEventListener('error', (event) => {
      logger.error('Global Error', event.error || new Error(event.message), {
        filename: event.filename,
        lineno: event.lineno,
        colno: event.colno
      })
    })

    // Log page navigation
    nuxtApp.hook('page:finish', () => {
      logger.debug('Page navigation completed', {
        path: window.location.pathname
      })
    })
  }

  // Provide logger to app
  return {
    provide: {
      logger
    }
  }
})
