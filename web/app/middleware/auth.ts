/**
 * Authentication middleware
 * Protects routes that require authentication
 */
export default defineNuxtRouteMiddleware(async (to) => {
  const { isAuthenticated, fetchUser } = useAuth();
  const accessToken = useCookie("access_token");

  // If not authenticated and trying to access protected route
  if (!accessToken.value && to.path.startsWith("/dashboard")) {
    return navigateTo("/login");
  }

  // If authenticated but user not loaded, fetch user data
  if (accessToken.value && !isAuthenticated.value) {
    try {
      await fetchUser();
    } catch (error) {
      // Token invalid, redirect to login
      return navigateTo("/login");
    }
  }

  // Redirect to dashboard if already authenticated and trying to access auth pages
  if (accessToken.value && (to.path === "/login" || to.path === "/register")) {
    return navigateTo("/dashboard");
  }
});
