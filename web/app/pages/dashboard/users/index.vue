<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
          Users
        </h1>
        <p class="mt-2 text-gray-600 dark:text-gray-400">
          Manage user accounts and permissions
        </p>
      </div>

      <UButton
        icon="i-lucide-user-plus"
        @click="showCreateModal = true"
        v-if="isAdmin"
      >
        Create User
      </UButton>
    </div>

    <!-- Filters -->
    <UCard class="mb-6">
      <div class="flex flex-col sm:flex-row gap-4">
        <UInput
          v-model="search"
          placeholder="Search users..."
          icon="i-lucide-search"
          class="flex-1"
        />

        <USelect
          v-model="statusFilter"
          :options="statusOptions"
          placeholder="Filter by status"
          class="w-full sm:w-48"
        />

        <UButton
          variant="ghost"
          color="gray"
          icon="i-lucide-refresh-cw"
          @click="refresh"
        >
          Refresh
        </UButton>
      </div>
    </UCard>

    <!-- Users Table -->
    <UCard>
      <div v-if="pending" class="space-y-3">
        <USkeleton class="h-12 w-full" v-for="i in 5" :key="i" />
      </div>

      <UTable
        v-else
        :rows="filteredUsers"
        :columns="columns"
        :loading="pending"
      >
        <template #name-data="{ row }">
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

        <template #status-data="{ row }">
          <UBadge :color="row.is_active ? 'green' : 'gray'" variant="soft">
            {{ row.is_active ? 'Active' : 'Inactive' }}
          </UBadge>
        </template>

        <template #role-data="{ row }">
          <UBadge :color="row.is_superuser ? 'red' : 'blue'" variant="soft">
            {{ row.is_superuser ? 'Superuser' : 'User' }}
          </UBadge>
        </template>

        <template #created-data="{ row }">
          <span class="text-sm text-gray-600 dark:text-gray-400">
            {{ formatDate(row.created_at) }}
          </span>
        </template>

        <template #actions-data="{ row }">
          <UDropdown :items="getUserActions(row)">
            <UButton
              variant="ghost"
              color="gray"
              icon="i-lucide-more-horizontal"
            />
          </UDropdown>
        </template>
      </UTable>

      <template #footer v-if="usersData">
        <div class="flex items-center justify-between">
          <p class="text-sm text-gray-600 dark:text-gray-400">
            Showing {{ usersData.items.length }} of {{ usersData.total }} users
          </p>

          <div class="flex gap-2">
            <UButton
              variant="ghost"
              color="gray"
              icon="i-lucide-chevron-left"
              :disabled="page === 1"
              @click="page--"
            />
            <UButton
              variant="ghost"
              color="gray"
              icon="i-lucide-chevron-right"
              :disabled="page >= usersData.pages"
              @click="page++"
            />
          </div>
        </div>
      </template>
    </UCard>

    <!-- Create User Modal -->
    <UModal v-model="showCreateModal">
      <UCard>
        <template #header>
          <h3 class="text-lg font-semibold">Create New User</h3>
        </template>

        <form @submit.prevent="handleCreateUser" class="space-y-4">
          <UFormGroup label="Email" required>
            <UInput v-model="newUser.email" type="email" />
          </UFormGroup>

          <UFormGroup label="Username" required>
            <UInput v-model="newUser.username" />
          </UFormGroup>

          <UFormGroup label="Full Name">
            <UInput v-model="newUser.full_name" />
          </UFormGroup>

          <UFormGroup label="Password" required>
            <UInput v-model="newUser.password" type="password" />
          </UFormGroup>

          <UFormGroup label="Active">
            <UToggle v-model="newUser.is_active" />
          </UFormGroup>

          <div class="flex justify-end gap-2">
            <UButton
              type="button"
              variant="ghost"
              color="gray"
              @click="showCreateModal = false"
            >
              Cancel
            </UButton>
            <UButton type="submit" :loading="creating">
              Create User
            </UButton>
          </div>
        </form>
      </UCard>
    </UModal>
  </div>
</template>

<script setup lang="ts">
import type { UserResponse, UserCreate, UserListResponse } from '~/types/api'

definePageMeta({
  middleware: 'auth',
  layout: 'dashboard'
})

useSeoMeta({
  title: 'Users',
  description: 'Manage users'
})

const { isAdmin } = useAuth()
const { apiFetch, useApiFetch } = useApi()
const toast = useToast()

const page = ref(1)
const limit = ref(10)
const search = ref('')
const statusFilter = ref<string>('all')

const { data: usersData, pending, refresh } = await useApiFetch<UserListResponse>('/users', {
  query: computed(() => ({
    skip: (page.value - 1) * limit.value,
    limit: limit.value
  }))
})

const columns = [
  { key: 'name', label: 'Name' },
  { key: 'status', label: 'Status' },
  { key: 'role', label: 'Role' },
  { key: 'created', label: 'Created' },
  { key: 'actions', label: '' }
]

const statusOptions = [
  { value: 'all', label: 'All Users' },
  { value: 'active', label: 'Active' },
  { value: 'inactive', label: 'Inactive' }
]

const filteredUsers = computed(() => {
  if (!usersData.value?.items) return []

  let users = usersData.value.items

  // Filter by search
  if (search.value) {
    const searchLower = search.value.toLowerCase()
    users = users.filter(u =>
      u.username.toLowerCase().includes(searchLower) ||
      u.email.toLowerCase().includes(searchLower) ||
      u.full_name?.toLowerCase().includes(searchLower)
    )
  }

  // Filter by status
  if (statusFilter.value === 'active') {
    users = users.filter(u => u.is_active)
  } else if (statusFilter.value === 'inactive') {
    users = users.filter(u => !u.is_active)
  }

  return users
})

const formatDate = (date: string) => {
  return new Date(date).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric'
  })
}

const getUserActions = (user: UserResponse) => {
  return [[
    {
      label: 'View Details',
      icon: 'i-lucide-eye',
      click: () => navigateTo(`/dashboard/users/${user.id}`)
    },
    {
      label: 'Edit User',
      icon: 'i-lucide-pencil',
      click: () => editUser(user)
    }
  ], [
    {
      label: user.is_active ? 'Deactivate' : 'Activate',
      icon: user.is_active ? 'i-lucide-user-x' : 'i-lucide-user-check',
      click: () => toggleUserStatus(user)
    },
    {
      label: 'Delete User',
      icon: 'i-lucide-trash-2',
      click: () => deleteUser(user)
    }
  ]]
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
      title: 'User created successfully',
      color: 'green'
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
      title: 'Failed to create user',
      description: error.data?.detail || 'An error occurred',
      color: 'red'
    })
  } finally {
    creating.value = false
  }
}

const editUser = (user: UserResponse) => {
  navigateTo(`/dashboard/users/${user.id}?mode=edit`)
}

const toggleUserStatus = async (user: UserResponse) => {
  try {
    await apiFetch(`/users/${user.id}`, {
      method: 'PATCH',
      body: { is_active: !user.is_active }
    })

    toast.add({
      title: 'User status updated',
      color: 'green'
    })

    refresh()
  } catch (error: any) {
    toast.add({
      title: 'Failed to update user',
      description: error.data?.detail || 'An error occurred',
      color: 'red'
    })
  }
}

const deleteUser = async (user: UserResponse) => {
  if (!confirm(`Are you sure you want to delete ${user.username}?`)) return

  try {
    await apiFetch(`/users/${user.id}`, {
      method: 'DELETE'
    })

    toast.add({
      title: 'User deleted successfully',
      color: 'green'
    })

    refresh()
  } catch (error: any) {
    toast.add({
      title: 'Failed to delete user',
      description: error.data?.detail || 'An error occurred',
      color: 'red'
    })
  }
}
</script>
