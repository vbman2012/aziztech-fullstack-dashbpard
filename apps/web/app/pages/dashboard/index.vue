<script setup lang="ts">
import { computed, reactive } from 'vue'
import { useAuth, useApi, useSeoMeta, definePageMeta } from '#imports'
import type { UserResponse } from '~/types/api'

definePageMeta({
  middleware: 'auth',
  layout: 'dashboard'
})

useSeoMeta({
  title: 'Dashboard',
  description: 'Management System Dashboard'
})

const { user } = useAuth()
const { useApiFetch } = useApi()

interface UsersResponse {
  items: UserResponse[]
}

// Fetch recent users
const { data: usersData, pending } = await useApiFetch<UsersResponse>('/users', {
  query: { limit: 5 }
})

const recentUsers = computed(() => (usersData.value as UsersResponse | null)?.items ?? [])

// Mock stats (you can fetch these from your API)
const stats = reactive({
  totalUsers: recentUsers.value.length || 0,
  activeUsers: recentUsers.value.filter((u: UserResponse) => u.is_active).length || 0,
  totalRoles: 3,
  totalPermissions: 9
})
</script>

<template>
  <div>
    <div class="mb-6">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
        Dashboard
      </h1>
      <p class="mt-2 text-gray-600 dark:text-gray-400">
        Welcome back, {{ user?.full_name || user?.username }}
      </p>
    </div>

    <!-- Loading Skeleton -->
    <div v-if="pending" class="space-y-6">
      <!-- Stats Grid Skeleton -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <UCard v-for="i in 4" :key="i">
          <div class="space-y-3">
            <USkeleton class="h-4 w-24" />
            <USkeleton class="h-8 w-16" />
          </div>
        </UCard>
      </div>

      <!-- Recent Users Skeleton -->
      <UCard>
        <template #header>
          <USkeleton class="h-6 w-32" />
        </template>
        <div class="space-y-4">
          <div v-for="i in 5" :key="i" class="flex items-center gap-3">
            <USkeleton class="h-10 w-10" :ui="{ rounded: 'rounded-full' }" />
            <div class="flex-1 space-y-2">
              <USkeleton class="h-4 w-40" />
              <USkeleton class="h-3 w-32" />
            </div>
          </div>
        </div>
      </UCard>
    </div>

    <!-- Content -->
    <div v-else>
      <!-- Stats Grid -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <UCard>
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-600 dark:text-gray-400">
                Total Users
              </p>
              <p class="text-2xl font-bold text-gray-900 dark:text-white">
                {{ stats.totalUsers }}
              </p>
            </div>
            <UIcon name="i-lucide-users" class="w-8 h-8 text-blue-500" />
          </div>
        </UCard>

        <UCard>
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-600 dark:text-gray-400">
                Active Users
              </p>
              <p class="text-2xl font-bold text-gray-900 dark:text-white">
                {{ stats.activeUsers }}
              </p>
            </div>
            <UIcon name="i-lucide-user-check" class="w-8 h-8 text-green-500" />
          </div>
        </UCard>

        <UCard>
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-600 dark:text-gray-400">
                Total Roles
              </p>
              <p class="text-2xl font-bold text-gray-900 dark:text-white">
                {{ stats.totalRoles }}
              </p>
            </div>
            <UIcon name="i-lucide-shield" class="w-8 h-8 text-purple-500" />
          </div>
        </UCard>

        <UCard>
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-600 dark:text-gray-400">
                Permissions
              </p>
              <p class="text-2xl font-bold text-gray-900 dark:text-white">
                {{ stats.totalPermissions }}
              </p>
            </div>
            <UIcon name="i-lucide-key" class="w-8 h-8 text-orange-500" />
          </div>
        </UCard>
      </div>

      <!-- Recent Activity -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <UCard>
          <template #header>
            <h2 class="text-lg font-semibold text-gray-900 dark:text-white">
              Recent Users
            </h2>
          </template>

          <div v-if="pending" class="space-y-3">
            <USkeleton v-for="i in 5" :key="i" class="h-12 w-full" />
          </div>

          <div v-else-if="recentUsers?.length" class="space-y-3">
            <div
              v-for="user in recentUsers"
              :key="user.id"
              class="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors"
            >
              <div class="flex items-center gap-3">
                <UAvatar :alt="user.username" size="sm" />
                <div>
                  <p class="font-medium text-gray-900 dark:text-white">
                    {{ user.full_name || user.username }}
                  </p>
                  <p class="text-sm text-gray-600 dark:text-gray-400">
                    {{ user.email }}
                  </p>
                </div>
              </div>
              <UBadge :color="user.is_active ? 'success' : 'neutral'" variant="soft">
                {{ user.is_active ? 'Active' : 'Inactive' }}
              </UBadge>
            </div>
          </div>

          <div v-else class="text-center py-8 text-gray-500 dark:text-gray-400">
            No recent users
          </div>

          <template #footer>
            <UButton
              to="/dashboard/users"
              variant="link"
              trailing-icon="i-lucide-arrow-right"
              :padded="false"
            >
              View all users
            </UButton>
          </template>
        </UCard>

        <UCard>
          <template #header>
            <h2 class="text-lg font-semibold text-gray-900 dark:text-white">
              Quick Actions
            </h2>
          </template>

          <div class="space-y-2">
            <UButton
              to="/dashboard/users?action=create"
              block
              color="primary"
              icon="i-lucide-user-plus"
            >
              Create New User
            </UButton>

            <UButton
              to="/dashboard/roles?action=create"
              block
              color="neutral"
              variant="soft"
              icon="i-lucide-shield-plus"
            >
              Create New Role
            </UButton>

            <UButton
              to="/dashboard/settings"
              block
              color="neutral"
              variant="soft"
              icon="i-lucide-settings"
            >
              System Settings
            </UButton>
          </div>
        </UCard>
      </div>
    </div>
  </div>
</template>
