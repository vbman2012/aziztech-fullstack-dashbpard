<script setup lang="ts">
import type { UserResponse, UserUpdate } from '~/types/api'

definePageMeta({
  middleware: 'auth',
  layout: 'dashboard'
})

const route = useRoute()
const router = useRouter()
const { apiFetch, useApiFetch } = useApi()
const toast = useToast()

const userId = computed(() => route.params.id as string)

const { data: userData, pending, refresh } = await useApiFetch<UserResponse>(`/users/${userId.value}`)

useSeoMeta({
  title: computed(() => userData.value?.username || 'User Details')
})

const isEditing = ref(false)
const updating = ref(false)
const editForm = reactive<UserUpdate>({})

const startEdit = () => {
  if (userData.value) {
    Object.assign(editForm, {
      email: userData.value.email,
      username: userData.value.username,
      full_name: userData.value.full_name,
      is_active: userData.value.is_active
    })
  }
  isEditing.value = true
}

const cancelEdit = () => {
  isEditing.value = false
  Object.keys(editForm).forEach(key => delete editForm[key as keyof UserUpdate])
}

const handleUpdate = async () => {
  try {
    updating.value = true
    await apiFetch(`/users/${userId.value}`, {
      method: 'PATCH',
      body: editForm
    })

    toast.add({
      title: 'User updated successfully',
      color: 'green'
    })

    isEditing.value = false
    refresh()
  } catch (error: any) {
    toast.add({
      title: 'Failed to update user',
      description: error.data?.detail || 'An error occurred',
      color: 'red'
    })
  } finally {
    updating.value = false
  }
}

const toggleStatus = async () => {
  if (!userData.value) { return }

  try {
    await apiFetch(`/users/${userId.value}`, {
      method: 'PATCH',
      body: { is_active: !userData.value.is_active }
    })

    toast.add({
      title: 'User status updated',
      color: 'green'
    })

    refresh()
  } catch (error: any) {
    toast.add({
      title: 'Failed to update status',
      description: error.data?.detail || 'An error occurred',
      color: 'red'
    })
  }
}

const handleDelete = async () => {
  if (!userData.value) { return }

  if (!confirm(`Are you sure you want to delete ${userData.value.username}? This action cannot be undone.`)) {
    return
  }

  try {
    await apiFetch(`/users/${userId.value}`, {
      method: 'DELETE'
    })

    toast.add({
      title: 'User deleted successfully',
      color: 'green'
    })

    router.push('/dashboard/users')
  } catch (error: any) {
    toast.add({
      title: 'Failed to delete user',
      description: error.data?.detail || 'An error occurred',
      color: 'red'
    })
  }
}

const formatDate = (date: string) => {
  return new Date(date).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}
</script>

<template>
  <div>
    <div class="mb-6">
      <UButton
        to="/dashboard/users"
        variant="ghost"
        color="gray"
        icon="i-lucide-arrow-left"
        class="mb-4"
      >
        Back to Users
      </UButton>

      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
            {{ userData?.full_name || userData?.username }}
          </h1>
          <p class="mt-2 text-gray-600 dark:text-gray-400">
            {{ userData?.email }}
          </p>
        </div>

        <UBadge :color="userData?.is_active ? 'green' : 'gray'" variant="soft" size="lg">
          {{ userData?.is_active ? 'Active' : 'Inactive' }}
        </UBadge>
      </div>
    </div>

    <div v-if="pending" class="space-y-4">
      <USkeleton class="h-64 w-full" />
    </div>

    <div v-else-if="userData" class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- User Info -->
      <div class="lg:col-span-2 space-y-6">
        <UCard>
          <template #header>
            <div class="flex items-center justify-between">
              <h2 class="text-lg font-semibold">
                User Information
              </h2>
              <UButton
                v-if="!isEditing"
                variant="ghost"
                color="gray"
                icon="i-lucide-pencil"
                @click="startEdit"
              >
                Edit
              </UButton>
            </div>
          </template>

          <form v-if="isEditing" class="space-y-4" @submit.prevent="handleUpdate">
            <UFormField label="Email">
              <UInput v-model="editForm.email" type="email" />
            </UFormField>

            <UFormField label="Username">
              <UInput v-model="editForm.username" />
            </UFormField>

            <UFormField label="Full Name">
              <UInput v-model="editForm.full_name" />
            </UFormField>

            <UFormField label="Status">
              <USwitch v-model="editForm.is_active" />
              <span class="ml-2 text-sm text-gray-600 dark:text-gray-400">
                {{ editForm.is_active ? 'Active' : 'Inactive' }}
              </span>
            </UFormField>

            <div class="flex gap-2">
              <UButton type="submit" :loading="updating">
                Save Changes
              </UButton>
              <UButton
                type="button"
                variant="ghost"
                color="gray"
                @click="cancelEdit"
              >
                Cancel
              </UButton>
            </div>
          </form>

          <dl v-else class="space-y-4">
            <div>
              <dt class="text-sm text-gray-600 dark:text-gray-400">
                Username
              </dt>
              <dd class="mt-1 text-gray-900 dark:text-white">
                {{ userData.username }}
              </dd>
            </div>
            <div>
              <dt class="text-sm text-gray-600 dark:text-gray-400">
                Email
              </dt>
              <dd class="mt-1 text-gray-900 dark:text-white">
                {{ userData.email }}
              </dd>
            </div>
            <div>
              <dt class="text-sm text-gray-600 dark:text-gray-400">
                Full Name
              </dt>
              <dd class="mt-1 text-gray-900 dark:text-white">
                {{ userData.full_name || '—' }}
              </dd>
            </div>
            <div>
              <dt class="text-sm text-gray-600 dark:text-gray-400">
                Account Type
              </dt>
              <dd class="mt-1">
                <UBadge :color="userData.is_superuser ? 'red' : 'blue'" variant="soft">
                  {{ userData.is_superuser ? 'Superuser' : 'Regular User' }}
                </UBadge>
              </dd>
            </div>
            <div>
              <dt class="text-sm text-gray-600 dark:text-gray-400">
                Created
              </dt>
              <dd class="mt-1 text-gray-900 dark:text-white">
                {{ formatDate(userData.created_at) }}
              </dd>
            </div>
            <div>
              <dt class="text-sm text-gray-600 dark:text-gray-400">
                Last Updated
              </dt>
              <dd class="mt-1 text-gray-900 dark:text-white">
                {{ formatDate(userData.updated_at) }}
              </dd>
            </div>
          </dl>
        </UCard>

        <!-- Permissions Card (if you implement permissions endpoint) -->
        <UCard>
          <template #header>
            <h2 class="text-lg font-semibold">
              Permissions
            </h2>
          </template>

          <p class="text-gray-600 dark:text-gray-400">
            User permissions will be displayed here once the permissions endpoint is implemented.
          </p>
        </UCard>
      </div>

      <!-- Actions Sidebar -->
      <div class="space-y-6">
        <UCard>
          <template #header>
            <h2 class="text-lg font-semibold">
              Actions
            </h2>
          </template>

          <div class="space-y-2">
            <UButton
              block
              variant="soft"
              color="blue"
              icon="i-lucide-mail"
            >
              Send Email
            </UButton>

            <UButton
              block
              variant="soft"
              :color="userData.is_active ? 'orange' : 'green'"
              :icon="userData.is_active ? 'i-lucide-user-x' : 'i-lucide-user-check'"
              @click="toggleStatus"
            >
              {{ userData.is_active ? 'Deactivate' : 'Activate' }}
            </UButton>

            <UButton
              block
              variant="soft"
              color="red"
              icon="i-lucide-trash-2"
              @click="handleDelete"
            >
              Delete User
            </UButton>
          </div>
        </UCard>
      </div>
    </div>

    <UAlert
      v-else
      color="red"
      variant="soft"
      title="User not found"
      description="The requested user could not be found."
    />
  </div>
</template>
