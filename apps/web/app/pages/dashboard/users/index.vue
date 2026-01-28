<script setup lang="ts">
import { ref, computed, reactive } from 'vue'
import {
  useI18n,
  useAuth,
  useApi,
  useToast,
  navigateTo,
  useSeoMeta,
  definePageMeta
} from '#imports'
import type { UserResponse, UserCreate, UserListResponse } from '~/types/api'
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

// Create user modal
const showCreateModal = ref(false)
const creating = ref(false)
const newUser = reactive<UserCreate>({
  email: '',
  username: '',
  password: '',
  full_name: '',
  is_active: true
})

const handleCreateUser = async () => {
  try {
    creating.value = true
    await apiFetch('/users', {
      method: 'POST',
      body: newUser
    })

    toast.add({
      title: t('users.createSuccess'),
      color: 'success'
    })

    showCreateModal.value = false
    refresh()

    // Reset form
    Object.assign(newUser, {
      email: '',
      username: '',
      password: '',
      full_name: '',
      is_active: true
    })
  } catch (error: any) {
    toast.add({
      title: t('errors.generic'),
      description: error.data?.detail || t('errors.generic'),
      color: 'error'
    })
  } finally {
    creating.value = false
  }
}

const toggleUserStatus = async (user: UserResponse) => {
  try {
    await apiFetch(`/users/${user.id}`, {
      method: 'PATCH',
      body: { is_active: !user.is_active }
    })

    toast.add({
      title: t('users.updateSuccess'),
      color: 'success'
    })

    refresh()
  } catch (error: any) {
    toast.add({
      title: t('errors.generic'),
      description: error.data?.detail || t('errors.generic'),
      color: 'error'
    })
  }
}

const deleteUser = async (user: UserResponse) => {
  try {
    await apiFetch(`/users/${user.id}`, {
      method: 'DELETE'
    })

    toast.add({
      title: t('users.deleteSuccess'),
      color: 'success'
    })

    refresh()
  } catch (error: any) {
    toast.add({
      title: t('errors.generic'),
      description: error.data?.detail || t('errors.generic'),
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
  } catch (error: any) {
    toast.add({
      title: t('errors.generic'),
      description: error.data?.detail || t('errors.generic'),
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
  } catch (error: any) {
    toast.add({
      title: t('errors.generic'),
      description: error.data?.detail || t('errors.generic'),
      color: 'error'
    })
  }
}
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
          {{ $t('users.title') }}
        </h1>
        <p class="mt-2 text-gray-600 dark:text-gray-400">
          {{ $t('users.list') }}
        </p>
      </div>

      <UButton v-if="isAdmin" icon="i-lucide-user-plus" @click="showCreateModal = true">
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
      :exportable="true"
      :importable="false"
      :page-size="10"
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

    <!-- Create User Modal -->
    <UModal v-model="showCreateModal">
      <UCard>
        <template #header>
          <h3 class="text-lg font-semibold">
            {{ $t('users.createUser') }}
          </h3>
        </template>

        <form class="space-y-4" @submit.prevent="handleCreateUser">
          <UFormField :label="$t('auth.email')" required>
            <UInput v-model="newUser.email" type="email" class="w-full" />
          </UFormField>

          <UFormField :label="$t('auth.username')" required>
            <UInput v-model="newUser.username" class="w-full" />
          </UFormField>

          <UFormField :label="$t('auth.fullName')">
            <UInput v-model="newUser.full_name" class="w-full" />
          </UFormField>

          <UFormField :label="$t('auth.password')" required>
            <UInput v-model="newUser.password" type="password" class="w-full" />
          </UFormField>

          <UFormField :label="$t('users.status')">
            <div class="flex items-center gap-2">
              <USwitch v-model="newUser.is_active" />
              <span class="text-sm">{{
                newUser.is_active ? $t('users.active') : $t('users.inactive')
              }}</span>
            </div>
          </UFormField>

          <div class="flex justify-end gap-2">
            <UButton type="button" variant="ghost" color="neutral" @click="showCreateModal = false">
              {{ $t('common.cancel') }}
            </UButton>
            <UButton type="submit" :loading="creating">
              {{ $t('common.create') }}
            </UButton>
          </div>
        </form>
      </UCard>
    </UModal>
  </div>
</template>
