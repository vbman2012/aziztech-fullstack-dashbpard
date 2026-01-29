<script setup lang="ts">
import { ref, computed } from 'vue'
import {
  useI18n,
  useAuth,
  useApi,
  useToast,
  navigateTo,
  useSeoMeta,
  definePageMeta
} from '#imports'
import { logger } from '~/utils/logger'
import type { UserResponse, UserListResponse } from '~/types/api'
import type { DataTableColumn, DataTableAction, DataTableBulkAction } from '~/types/datatable'

definePageMeta({
  middleware: 'auth',
  layout: 'dashboard'
})

const { t } = useI18n()

useSeoMeta({
  title: () => t('users.title'),
  description: () => t('users.list')
})

const { isAdmin } = useAuth()
const { apiFetch, useApiFetch } = useApi()
const toast = useToast()

const selectedUsers = ref<UserResponse[]>([])

const {
  data: usersData,
  pending,
  refresh
} = await useApiFetch<UserListResponse>('/users', {
  query: {
    skip: 0,
    limit: 100 // Get all for client-side pagination
  }
})

// Define columns with i18n support
const columns = computed<DataTableColumn<UserResponse>[]>(() => [
  {
    id: 'name',
    key: 'username',
    label: t('auth.username'),
    sortable: true,
    filterable: true,
    filterType: 'text'
  },
  {
    id: 'status',
    key: 'is_active',
    label: t('users.status'),
    sortable: true,
    filterable: true,
    filterType: 'select',
    filterOptions: [
      { label: t('users.active'), value: true },
      { label: t('users.inactive'), value: false }
    ]
  },
  {
    id: 'role',
    key: 'is_superuser',
    label: t('users.role'),
    sortable: true,
    filterable: true,
    filterType: 'boolean'
  },
  {
    id: 'created_at',
    key: 'created_at',
    label: t('users.createdAt'),
    sortable: true,
    filterable: true,
    filterType: 'date',
    exportFormatter: (value) => formatDate(value)
  }
])

// Define row actions
const rowActions = computed<DataTableAction<UserResponse>[]>(() => [
  {
    id: 'view',
    label: t('common.view') || 'View',
    icon: 'i-lucide-eye',
    onClick: async (row) => {
      await navigateTo(`/dashboard/users/${row.id}`)
    }
  },
  {
    id: 'edit',
    label: t('common.edit'),
    icon: 'i-lucide-pencil',
    onClick: async (row) => {
      await navigateTo(`/dashboard/users/${row.id}?mode=edit`)
    }
  },
  {
    id: 'toggle-status',
    label: t('users.toggleStatus') || 'Toggle Status',
    icon: 'i-lucide-toggle-left',
    onClick: async (row) => {
      await toggleUserStatus(row)
    }
  },
  {
    id: 'delete',
    label: t('common.delete'),
    icon: 'i-lucide-trash-2',
    color: 'error',
    onClick: async (row) => {
      await deleteUser(row)
    },
    confirm: {
      title: t('users.deleteUser'),
      description: t('users.deleteConfirm')
    }
  }
])

// Define bulk actions
const bulkActions = computed<DataTableBulkAction<UserResponse>[]>(() => [
  {
    id: 'bulk-delete',
    label: t('common.delete'),
    icon: 'i-lucide-trash-2',
    color: 'error',
    minSelection: 1,
    onClick: async (selected) => {
      await bulkDeleteUsers(selected)
    },
    confirm: {
      title: t('users.deleteUser'),
      description: t('users.deleteConfirm')
    }
  },
  {
    id: 'bulk-activate',
    label: t('users.activate') || 'Activate',
    icon: 'i-lucide-user-check',
    color: 'success',
    minSelection: 1,
    onClick: async (selected) => {
      await bulkUpdateStatus(selected, true)
    }
  },
  {
    id: 'bulk-deactivate',
    label: t('users.deactivate') || 'Deactivate',
    icon: 'i-lucide-user-x',
    color: 'warning',
    minSelection: 1,
    onClick: async (selected) => {
      await bulkUpdateStatus(selected, false)
    }
  }
])

const formatDate = (date: string) => {
  return new Date(date).toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric'
  })
}

const handleRowClick = (row: UserResponse) => {
  navigateTo(`/dashboard/users/${row.id}`)
}

const toggleUserStatus = async (user: UserResponse) => {
  try {
    logger.info('Toggling user status', { userId: user.id, currentStatus: user.is_active })

    await apiFetch(`/users/${user.id}`, {
      method: 'PATCH',
      body: { is_active: !user.is_active }
    })

    logger.info('User status toggled successfully', { userId: user.id, newStatus: !user.is_active })

    toast.add({
      title: t('users.updateSuccess'),
      color: 'success'
    })

    refresh()
  } catch (error) {
    logger.error('Failed to toggle user status', error as Error, { userId: user.id })

    toast.add({
      title: t('errors.generic'),
      description: (error as any).data?.detail || t('errors.generic'),
      color: 'error'
    })
  }
}

const deleteUser = async (user: UserResponse) => {
  try {
    logger.warn('Deleting user', { userId: user.id, username: user.username })

    await apiFetch(`/users/${user.id}`, {
      method: 'DELETE'
    })

    logger.info('User deleted successfully', { userId: user.id })

    toast.add({
      title: t('users.deleteSuccess'),
      color: 'success'
    })

    refresh()
  } catch (error) {
    logger.error('Failed to delete user', error as Error, { userId: user.id })

    toast.add({
      title: t('errors.generic'),
      description: (error as any).data?.detail || t('errors.generic'),
      color: 'error'
    })
  }
}

const bulkDeleteUsers = async (users: UserResponse[]) => {
  try {
    await Promise.all(users.map((user) => apiFetch(`/users/${user.id}`, { method: 'DELETE' })))

    toast.add({
      title: t('users.deleteSuccess'),
      color: 'success'
    })

    refresh()
  } catch (error) {
    toast.add({
      title: t('errors.generic'),
      description: (error as any).data?.detail || t('errors.generic'),
      color: 'error'
    })
  }
}

const bulkUpdateStatus = async (users: UserResponse[], status: boolean) => {
  try {
    await Promise.all(
      users.map((user) =>
        apiFetch(`/users/${user.id}`, {
          method: 'PATCH',
          body: { is_active: status }
        })
      )
    )

    toast.add({
      title: t('users.updateSuccess'),
      color: 'success'
    })

    refresh()
  } catch (error) {
    toast.add({
      title: t('errors.generic'),
      description: (error as any).data?.detail || t('errors.generic'),
      color: 'error'
    })
  }
}
</script>

<template>
  <div>
    <!-- Loading Skeleton -->
    <div v-if="pending" class="space-y-6">
      <div class="flex items-center justify-between">
        <div class="space-y-3 flex-1">
          <USkeleton class="h-9 w-48" />
          <USkeleton class="h-5 w-64" />
        </div>
        <USkeleton class="h-10 w-32" />
      </div>

      <UCard>
        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <USkeleton class="h-10 w-64" />
            <USkeleton class="h-10 w-24" />
          </div>
          <div class="space-y-3">
            <USkeleton class="h-12 w-full" />
            <USkeleton class="h-12 w-full" />
            <USkeleton class="h-12 w-full" />
            <USkeleton class="h-12 w-full" />
            <USkeleton class="h-12 w-full" />
          </div>
        </div>
      </UCard>
    </div>

    <!-- Content -->
    <div v-else>
      <div class="flex items-center justify-between mb-6">
        <div>
          <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
            {{ $t('users.title') }}
          </h1>
          <p class="mt-2 text-gray-600 dark:text-gray-400">
            {{ $t('users.list') }}
          </p>
        </div>

        <UButton
          v-if="isAdmin"
          icon="i-lucide-user-plus"
          @click="navigateTo('/dashboard/users/create')"
        >
          {{ $t('users.createUser') }}
        </UButton>
      </div>

      <!-- Users DataTable -->
      <DataTable
        :data="usersData?.items || []"
        :columns="columns"
        :loading="pending"
        :actions="rowActions"
        :bulk-actions="bulkActions"
        row-key="id"
        :empty-text="$t('users.noUsers')"
        empty-icon="i-lucide-users"
        exportable
        importable
        :page-size="10"
        prevent-import-modal
        @row-click="handleRowClick"
        @update:selected="selectedUsers = $event"
      >
        <!-- Name column -->
        <template #cell-name="{ row }">
          <div class="flex items-center gap-3">
            <UAvatar :alt="row.username" size="sm" />
            <div>
              <p class="font-medium text-gray-900 dark:text-white">
                {{ row.full_name || row.username }}
              </p>
              <p class="text-sm text-gray-600 dark:text-gray-400">
                {{ row.email }}
              </p>
            </div>
          </div>
        </template>

        <!-- Status column -->
        <template #cell-status="{ row }">
          <UBadge :color="row.is_active ? 'success' : 'neutral'" variant="soft">
            {{ row.is_active ? $t('users.active') : $t('users.inactive') }}
          </UBadge>
        </template>

        <!-- Role column -->
        <template #cell-role="{ row }">
          <UBadge :color="row.is_superuser ? 'error' : 'info'" variant="soft">
            {{ row.is_superuser ? 'Superuser' : 'User' }}
          </UBadge>
        </template>

        <!-- Created column -->
        <template #cell-created_at="{ row }">
          <span class="text-sm text-gray-600 dark:text-gray-400">
            {{ formatDate(row.created_at) }}
          </span>
        </template>

        <!-- Custom actions slot -->
        <template #actions>
          <UButton
            variant="ghost"
            color="neutral"
            icon="i-lucide-refresh-cw"
            @click="() => refresh()"
          >
            {{ $t('common.refresh') || 'Refresh' }}
          </UButton>
        </template>
      </DataTable>
    </div>
  </div>
</template>
