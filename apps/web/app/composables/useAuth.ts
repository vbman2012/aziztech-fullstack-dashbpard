/**
 * Authentication composable
 * Manages user authentication state and operations
 */
import { computed, ref } from 'vue'
import { useState, useCookie, useRouter, navigateTo } from '#imports'
import { useApi } from './useApi'
import { logger } from '~/utils/logger'
import type {
  LoginRequest,
  RegisterRequest,
  Token,
  UserResponse,
  TOTPRequiredResponse,
  TOTPLoginVerifyRequest
} from '~/types/api'

// Type for login response which can be either Token or TOTPRequiredResponse
type LoginResponse = Token | TOTPRequiredResponse

// Type guard to check if response requires 2FA
const requires2FA = (response: LoginResponse): response is TOTPRequiredResponse => {
  return 'requires_totp' in response && response.requires_totp === true
}

export const useAuth = () => {
  const { apiFetch, clearAuth } = useApi()
  const router = useRouter()

  // Reactive state
  const user = useState<UserResponse | null>('user', () => null)
  const isAuthenticated = computed(() => !!user.value)
  const isLoading = ref(false)

  // Tokens
  const accessToken = useCookie('access_token', {
    maxAge: 60 * 30, // 30 minutes
    sameSite: 'lax' as const
  })
  const refreshToken = useCookie('refresh_token', {
    maxAge: 60 * 60 * 24 * 7, // 7 days
    sameSite: 'lax' as const
  })

  /**
   * Login user
   * Returns requires2FA: true with temp_token if 2FA verification is needed
   */
  const login = async (credentials: LoginRequest) => {
    try {
      isLoading.value = true
      logger.info('Login attempt', { username: credentials.username })

      const data = await apiFetch<LoginResponse>('/auth/login', {
        method: 'POST',
        body: credentials
      })

      // Check if 2FA is required
      if (requires2FA(data)) {
        logger.info('2FA verification required', { username: credentials.username })
        return {
          success: false,
          requires2FA: true,
          tempToken: data.temp_token,
          message: data.message
        }
      }

      // Store tokens (normal login without 2FA)
      accessToken.value = data.access_token
      refreshToken.value = data.refresh_token

      // Fetch user profile with the new token directly (avoid race condition)
      await fetchUser(data.access_token)

      logger.info('Login successful', { username: credentials.username })

      // Redirect to dashboard
      await router.push('/dashboard')

      return { success: true }
    } catch (error: any) {
      logger.error('Login failed', error, { username: credentials.username })
      return {
        success: false,
        error: error.data?.detail || 'Login failed'
      }
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Complete login with 2FA code
   */
  const verify2FA = async (tempToken: string, code: string) => {
    try {
      isLoading.value = true
      logger.info('2FA verification attempt')

      const data = await apiFetch<Token>('/auth/login/verify-2fa', {
        method: 'POST',
        body: { temp_token: tempToken, code } as TOTPLoginVerifyRequest
      })

      // Store tokens
      accessToken.value = data.access_token
      refreshToken.value = data.refresh_token

      // Fetch user profile
      await fetchUser(data.access_token)

      logger.info('2FA verification successful')

      // Redirect to dashboard
      await router.push('/dashboard')

      return { success: true }
    } catch (error: any) {
      logger.error('2FA verification failed', error)
      return {
        success: false,
        error: error.data?.detail || 'Invalid verification code'
      }
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Register new user
   */
  const register = async (data: RegisterRequest) => {
    try {
      isLoading.value = true
      logger.info('Registration attempt', { username: data.username, email: data.email })

      await apiFetch('/auth/register', {
        method: 'POST',
        body: data
      })

      logger.info('Registration successful', { username: data.username })

      // Auto-login after registration
      return await login({
        username: data.username,
        password: data.password
      })
    } catch (error: any) {
      logger.error('Registration failed', error, { username: data.username, email: data.email })
      return {
        success: false,
        error: error.data?.detail || 'Registration failed'
      }
    } finally {
      isLoading.value = false
    }
  }

  /**
   * Logout user
   */
  const logout = async () => {
    try {
      logger.info('Logout initiated', { username: user.value?.username })

      // Send logout request with refresh token to blacklist it
      await apiFetch('/auth/logout', {
        method: 'POST',
        body: { refresh_token: refreshToken.value }
      })
    } catch (error) {
      logger.warn('Logout API call failed', { error })
      // Ignore errors on logout - still clear local state
    } finally {
      // Clear tokens and user state
      accessToken.value = null
      refreshToken.value = null
      user.value = null

      // Also clear via useApi's clearAuth
      clearAuth()

      logger.info('Logout complete')

      // Redirect to login
      await navigateTo('/login')
    }
  }

  /**
   * Fetch current user profile
   * @param token - Optional access token to use (bypasses cookie for immediate use after login)
   */
  const fetchUser = async (token?: string) => {
    try {
      logger.debug('Fetching user profile')

      // Use provided token or fall back to cookie
      const authToken = token || accessToken.value

      const data = await apiFetch<UserResponse>('/auth/me', {
        headers: authToken ? { Authorization: `Bearer ${authToken}` } : undefined
      })
      user.value = data
      logger.debug('User profile fetched', { username: data.username, email: data.email })
      return data
    } catch (error) {
      logger.error('Failed to fetch user profile', error as Error)
      user.value = null
      throw error
    }
  }

  /**
   * Check if user has permission
   */
  const hasPermission = (permission: string): boolean => {
    if (!user.value) {
      return false
    }
    if (user.value.is_superuser) {
      return true
    }
    // TODO: Check user permissions when API returns them
    return false
  }

  /**
   * Check if user is admin
   */
  const isAdmin = computed(() => user.value?.is_superuser || false)

  return {
    user,
    isAuthenticated,
    isLoading,
    isAdmin,
    login,
    verify2FA,
    register,
    logout,
    fetchUser,
    hasPermission
  }
}
