/**
 * API client composable with authentication support
 * Handles token management and API requests
 */
import type { UseFetchOptions } from "nuxt/app";

export const useApi = () => {
  const config = useRuntimeConfig();
  const baseURL = config.public.apiBase || "http://localhost:8000/api/v1";

  // Get tokens from cookie
  const accessToken = useCookie("access_token");
  const refreshToken = useCookie("refresh_token");

  /**
   * Create authenticated fetch instance
   */
  const apiFetch = $fetch.create({
    baseURL,
    async onRequest({ options }) {
      // Add auth header if token exists
      if (accessToken.value) {
        options.headers = {
          ...options.headers,
          Authorization: `Bearer ${accessToken.value}`,
        };
      }
    },
    async onResponseError({ response }) {
      // Handle 401 Unauthorized - try to refresh token
      if (response.status === 401 && refreshToken.value) {
        try {
          // Attempt token refresh
          const data = await $fetch<{
            access_token: string;
            refresh_token: string;
          }>(`${baseURL}/auth/refresh`, {
            method: "POST",
            body: { refresh_token: refreshToken.value },
          });

          // Update tokens
          accessToken.value = data.access_token;
          refreshToken.value = data.refresh_token;

          // Retry original request
          return $fetch(response.url, {
            ...response._data,
            headers: {
              ...response._data?.headers,
              Authorization: `Bearer ${data.access_token}`,
            },
          });
        } catch (error) {
          // Refresh failed, clear tokens and redirect to login
          accessToken.value = null;
          refreshToken.value = null;
          navigateTo("/login");
        }
      }
    },
  });

  /**
   * Composable-friendly fetch with auto-refresh
   */
  const useApiFetch = <T>(url: string, options?: UseFetchOptions<T>) => {
    return useFetch<T>(url, {
      ...options,
      baseURL,
      headers: {
        ...options?.headers,
        ...(accessToken.value && {
          Authorization: `Bearer ${accessToken.value}`,
        }),
      },
      watch: false,
    });
  };

  return {
    apiFetch,
    useApiFetch,
    baseURL,
  };
};
