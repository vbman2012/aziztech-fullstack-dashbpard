/**
 * API client composable with authentication support
 * Handles token management and API requests
 */
import type { UseFetchOptions } from 'nuxt/app'
import { useRuntimeConfig, useCookie, useFetch, navigateTo } from '#imports'
import { logger } from '~/utils/logger'

// Flag to prevent multiple refresh attempts
let isRefreshing = false
let refreshPromise: Promise<boolean> | null = null

export const useApi = () => {
  const config = useRuntimeConfig()
  const baseURL = (config.public.apiBase as string) || 'http://localhost:8000/api/v1'

  // Get tokens from cookie
  const accessToken = useCookie('access_token', {
    maxAge: 60 * 30, // 30 minutes
    sameSite: 'lax' as const
  })
  const refreshToken = useCookie('refresh_token', {
    maxAge: 60 * 60 * 24 * 7, // 7 days
    sameSite: 'lax' as const
  })

  /**
   * Refresh the access token
   */
  const refreshAccessToken = async (): Promise<boolean> => {
    if (!refreshToken.value) {
      return false
    }

    // If already refreshing, wait for that to complete
    if (isRefreshing && refreshPromise) {
      return refreshPromise
    }

    isRefreshing = true
    refreshPromise = (async () => {
      try {
        logger.info('Attempting token refresh')

        const data = await $fetch<{
          access_token: string
          refresh_token: string
        }>(`${baseURL}/auth/refresh`, {
          method: 'POST',
          body: { refresh_token: refreshToken.value }
        })

        // Update tokens
        accessToken.value = data.access_token
        refreshToken.value = data.refresh_token

        logger.info('Token refresh successful')
        return true
      } catch (error) {
        logger.warn('Token refresh failed', {
          error: error instanceof Error ? error.message : String(error)
        })
        // Clear tokens on refresh failure
        accessToken.value = null
        refreshToken.value = null
        return false
      } finally {
        isRefreshing = false
        refreshPromise = null
      }
    })()

    return refreshPromise
  }

  /**
   * Clear all auth state
   */
  const clearAuth = () => {
    accessToken.value = null
    refreshToken.value = null
  }

  /**
   * Create authenticated fetch instance
   */
  const apiFetch = $fetch.create({
    baseURL,
    async onRequest({ request, options }) {
      // Log API request in development
      logger.debug('API Request', {
        url: request,
        method: options.method || 'GET',
        hasAuth: !!accessToken.value
      })

      // Add auth header if token exists
      if (accessToken.value) {
        options.headers = new Headers(options.headers)
        options.headers.set('Authorization', `Bearer ${accessToken.value}`)
      }
    },
    async onResponse({ request, response }) {
      // Log successful API response
      logger.debug('API Response', {
        url: request,
        status: response.status,
        statusText: response.statusText
      })
    },
    async onResponseError({ request, response, options }) {
      // Log API error
      logger.error('API Error', new Error(`${response.status} ${response.statusText}`), {
        url: request,
        method: options.method || 'GET',
        status: response.status,
        statusText: response.statusText,
        data: response._data
      })

      // Handle 401 Unauthorized - try to refresh token
      if (response.status === 401 && refreshToken.value && !isRefreshing) {
        const refreshed = await refreshAccessToken()

        if (refreshed) {
          // Retry original request with new token
          const retryOptions = { ...options } as Record<string, unknown>
          retryOptions.headers = new Headers(options.headers)
          ;(retryOptions.headers as Headers).set('Authorization', `Bearer ${accessToken.value}`)

          // Build full URL for retry
          const url =
            typeof request === 'string'
              ? request.startsWith('http')
                ? request
                : `${baseURL}${request}`
              : request

          return $fetch(url, retryOptions as Parameters<typeof $fetch>[1])
        } else {
          // Refresh failed, redirect to login
          navigateTo('/login')
        }
      }
    },
    async onRequestError({ request, error, options }) {
      // Log request error (network error, timeout, etc.)
      logger.error('API Request Error', error as Error, {
        url: request,
        method: options.method || 'GET'
      })
    }
  })

  /**
   * Composable-friendly fetch with auto-refresh
   */
  const useApiFetch = <T = unknown>(url: string, options?: Omit<UseFetchOptions<T>, 'baseURL'>) => {
    return useFetch(url, {
      ...options,
      baseURL,
      headers: {
        ...options?.headers,
        ...(accessToken.value && {
          Authorization: `Bearer ${accessToken.value}`
        })
      },
      watch: false
    } as UseFetchOptions<T>)
  }

  return {
    apiFetch,
    useApiFetch,
    baseURL,
    clearAuth,
    refreshAccessToken
  }
}
