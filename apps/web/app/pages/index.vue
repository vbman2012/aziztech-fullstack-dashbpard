<script setup lang="ts">
const { isAuthenticated } = useAuth()

useSeoMeta({
  title: 'Management System - Home',
  description: 'Powerful PDF processing and management platform'
})
</script>

<template>
  <div>
    <UContainer>
      <UPageHero
        title="Management System Dashboard"
        description="Powerful PDF processing and management platform with role-based access control"
      >
        <template #links>
          <UButton
            v-if="isAuthenticated"
            to="/dashboard"
            icon="i-lucide-layout-dashboard"
            trailing-icon="i-lucide-arrow-right"
            size="xl"
          >
            Go to Dashboard
          </UButton>

          <UButton
            v-else
            to="/login"
            icon="i-lucide-log-in"
            trailing-icon="i-lucide-arrow-right"
            size="xl"
          >
            Sign In
          </UButton>

          <UButton
            to="/register"
            color="neutral"
            variant="subtle"
            trailing-icon="i-lucide-arrow-right"
            size="xl"
          >
            Create Account
          </UButton>
        </template>
      </UPageHero>

      <!-- Features -->
      <UPageSection
        id="features"
        title="Key Features"
        description="Everything you need for secure PDF processing and user management"
        :features="[
          {
            icon: 'i-lucide-shield-check',
            title: 'Secure Authentication',
            description:
              'JWT-based authentication with role-based access control and permission management'
          },
          {
            icon: 'i-lucide-users',
            title: 'User Management',
            description:
              'Complete CRUD operations with granular permission controls and role assignment'
          },
          {
            icon: 'i-lucide-zap',
            title: 'Fast & Modern',
            description:
              'Built with Nuxt 4, FastAPI, and modern best practices for optimal performance'
          },
          {
            icon: 'i-lucide-database',
            title: 'Database Migrations',
            description:
              'Version-controlled schema changes with Alembic for safe production deployments'
          },
          {
            icon: 'i-lucide-lock',
            title: 'Permission System',
            description: 'Granular permission-based authorization at the resource and action level'
          },
          {
            icon: 'i-lucide-code-2',
            title: 'Type-Safe API',
            description: 'Full TypeScript support with auto-generated types from Pydantic schemas'
          }
        ]"
      />

      <UPageSection>
        <UPageCTA
          title="Ready to get started?"
          description="Sign in to access the dashboard or create a new account to begin managing your Management System."
          variant="subtle"
          :links="[
            {
              label: 'Sign In',
              to: '/login',
              trailingIcon: 'i-lucide-arrow-right',
              color: 'neutral'
            },
            {
              label: 'Create Account',
              to: '/register',
              icon: 'i-lucide-user-plus',
              color: 'neutral',
              variant: 'outline'
            }
          ]"
        />
      </UPageSection>
    </UContainer>
  </div>
</template>
