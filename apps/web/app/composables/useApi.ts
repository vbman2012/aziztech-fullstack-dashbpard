/**
 * API client composable with authentication support
 * Handles token management and API requests
 */
import type { UseFetchOptions } from 'nuxt/app'
import { useRuntimeConfig, useCookie, useFetch, navigateTo } from '#imports'
import { logger } from '~/utils/logger'

export const useApi = () => {
  const config = useRuntimeConfig()
  const baseURL = (config.public.apiBase as string) || 'http://localhost:8000/api/v1'

  // Get tokens from cookie
  const accessToken = useCookie('access_token')
  const refreshToken = useCookie('refresh_token')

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
      if (response.status === 401 && refreshToken.value) {
        try {
          logger.info('Attempting token refresh')

          // Attempt token refresh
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

          // Retry original request
          return $fetch(response.url, {
            ...response._data,
            headers: {
              ...response._data?.headers,
              Authorization: `Bearer ${data.access_token}`
            }
          })
        } catch (error) {
          // Refresh failed, clear tokens and redirect to login
          logger.warn('Token refresh failed, redirecting to login', {
            error: error instanceof Error ? error.message : String(error)
          })

          accessToken.value = null
          refreshToken.value = null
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
    baseURL
  }
}
