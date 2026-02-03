<script setup lang="ts">
import { ref, reactive, computed, watch } from 'vue'
import {
  useRoute,
  useRouter,
  useToast,
  useApi,
  useI18n,
  useSeoMeta,
  definePageMeta,
  navigateTo
} from '#imports'
import type { UserResponse } from '~/types/api'

definePageMeta({
  middleware: 'auth',
  layout: 'dashboard'
})

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const { apiFetch, useApiFetch } = useApi()
const toast = useToast()

const userId = computed(() => route.params.id as string)
const mode = ref<'view' | 'edit'>(route.query.mode === 'edit' ? 'edit' : 'view')

// Fetch user data
const {
  data: userData,
  pending,
  refresh
} = await useApiFetch<UserResponse>(`/users/${userId.value}`)

useSeoMeta({
  title: () => `${userData.value?.username || 'User'} - ${t('users.title')}`,
  description: () => t('users.userDetails')
})

const editing = ref(false)
const editForm = reactive({
  email: '',
  username: '',
  full_name: '',
  is_active: false
})

// Initialize form when user data is loaded
watch(
  userData,
  (newUser) => {
    if (newUser) {
      editForm.email = newUser.email
      editForm.username = newUser.username
      editForm.full_name = newUser.full_name || ''
      editForm.is_active = newUser.is_active
    }
  },
  { immediate: true }
)

const toggleMode = () => {
  if (mode.value === 'view') {
    mode.value = 'edit'
  } else {
    mode.value = 'view'
    // Reset form to original values
    if (userData.value) {
      editForm.email = userData.value.email
      editForm.username = userData.value.username
      editForm.full_name = userData.value.full_name || ''
      editForm.is_active = userData.value.is_active
    }
  }
}

const handleUpdate = async () => {
  try {
    editing.value = true
    await apiFetch(`/users/${userId.value}`, {
      method: 'PATCH',
      body: editForm
    })

    toast.add({
      title: t('users.updateSuccess'),
      color: 'success'
    })

    await refresh()
    mode.value = 'view'
  } catch (error: any) {
    toast.add({
      title: t('errors.generic'),
      description: error.data?.detail || t('errors.generic'),
      color: 'error'
    })
  } finally {
    editing.value = false
  }
}

const handleDelete = async () => {
  try {
    await apiFetch(`/users/${userId.value}`, {
      method: 'DELETE'
    })

    toast.add({
      title: t('users.deleteSuccess'),
      color: 'success'
    })

    await navigateTo('/dashboard/users')
  } catch (error: any) {
    toast.add({
      title: t('errors.generic'),
      description: error.data?.detail || t('errors.generic'),
      color: 'error'
    })
  }
}

const handleBack = () => {
  navigateTo('/dashboard/users')
}

const formatDate = (date: string) => {
  return new Date(date).toLocaleDateString(undefined, {
    month: 'long',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}
</script>

<template>
  <div class="max-w-8xl mx-auto">
    <!-- Header -->
    <div class="mb-8">
      <div class="flex items-center justify-between mb-4">
        <div class="flex items-center gap-3">
          <UButton
            icon="i-lucide-arrow-left"
            variant="ghost"
            color="neutral"
            size="sm"
            @click="handleBack"
          />
          <div>
            <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
              {{ userData?.username || 'Loading...' }}
            </h1>
            <p class="text-sm text-gray-600 dark:text-gray-400">
              {{ userData?.email }}
            </p>
          </div>
        </div>

        <div class="flex items-center gap-3">
          <UButton
            v-if="mode === 'view'"
            icon="i-lucide-pencil"
            variant="outline"
            @click="toggleMode"
          >
            {{ $t('common.edit') }}
          </UButton>
          <UButton
            v-if="mode === 'view'"
            icon="i-lucide-trash-2"
            color="error"
            variant="outline"
            @click="handleDelete"
          >
            {{ $t('common.delete') }}
          </UButton>
        </div>
      </div>
    </div>

    <!-- Loading Skeleton -->
    <div v-if="pending" class="space-y-6">
      <UCard>
        <template #header>
          <USkeleton class="h-7 w-40" />
        </template>
        <div class="space-y-6">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div class="space-y-2">
              <USkeleton class="h-4 w-20" />
              <USkeleton class="h-6 w-48" />
            </div>
            <div class="space-y-2">
              <USkeleton class="h-4 w-20" />
              <USkeleton class="h-6 w-40" />
            </div>
            <div class="space-y-2">
              <USkeleton class="h-4 w-24" />
              <USkeleton class="h-6 w-36" />
            </div>
            <div class="space-y-2">
              <USkeleton class="h-4 w-16" />
              <USkeleton class="h-6 w-24" />
            </div>
            <div class="space-y-2">
              <USkeleton class="h-4 w-16" />
              <USkeleton class="h-6 w-20" />
            </div>
            <div class="space-y-2">
              <USkeleton class="h-4 w-24" />
              <USkeleton class="h-6 w-44" />
            </div>
          </div>
        </div>
      </UCard>
    </div>

    <div v-else-if="userData" class="space-y-6">
      <!-- View Mode -->
      <UCard v-if="mode === 'view'">
        <template #header>
          <h3 class="text-xl font-semibold text-gray-900 dark:text-white">
            {{ $t('users.userDetails') || 'User Details' }}
          </h3>
        </template>

        <div class="space-y-6">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <!-- Email -->
            <div>
              <label class="block text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">
                {{ $t('auth.email') }}
              </label>
              <div class="flex items-center gap-2">
                <UIcon name="i-lucide-mail" class="w-5 h-5 text-gray-400" />
                <p class="text-base text-gray-900 dark:text-white">
                  {{ userData.email }}
                </p>
              </div>
            </div>

            <!-- Username -->
            <div>
              <label class="block text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">
                {{ $t('auth.username') }}
              </label>
              <div class="flex items-center gap-2">
                <UIcon name="i-lucide-user" class="w-5 h-5 text-gray-400" />
                <p class="text-base text-gray-900 dark:text-white">
                  {{ userData.username }}
                </p>
              </div>
            </div>

            <!-- Full Name -->
            <div>
              <label class="block text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">
                {{ $t('auth.fullName') }}
              </label>
              <div class="flex items-center gap-2">
                <UIcon name="i-lucide-user-circle" class="w-5 h-5 text-gray-400" />
                <p class="text-base text-gray-900 dark:text-white">
                  {{ userData.full_name || 'N/A' }}
                </p>
              </div>
            </div>

            <!-- Status -->
            <div>
              <label class="block text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">
                {{ $t('users.status') }}
              </label>
              <UBadge :color="userData.is_active ? 'success' : 'neutral'" variant="soft" size="lg">
                {{ userData.is_active ? $t('users.active') : $t('users.inactive') }}
              </UBadge>
            </div>

            <!-- Role -->
            <div>
              <label class="block text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">
                {{ $t('users.role') }}
              </label>
              <UBadge :color="userData.is_superuser ? 'error' : 'info'" variant="soft" size="lg">
                {{ userData.is_superuser ? 'Superuser' : 'User' }}
              </UBadge>
            </div>

            <!-- Created At -->
            <div>
              <label class="block text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">
                {{ $t('users.createdAt') }}
              </label>
              <div class="flex items-center gap-2">
                <UIcon name="i-lucide-calendar" class="w-5 h-5 text-gray-400" />
                <p class="text-base text-gray-900 dark:text-white">
                  {{ formatDate(userData.created_at) }}
                </p>
              </div>
            </div>
          </div>
        </div>
      </UCard>

      <!-- Edit Mode -->
      <UCard v-else>
        <template #header>
          <h3 class="text-xl font-semibold text-gray-900 dark:text-white">
            {{ $t('users.editUser') || 'Edit User' }}
          </h3>
        </template>

        <form class="space-y-6" @submit.prevent="handleUpdate">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <!-- Email -->
            <div class="space-y-2">
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300">
                {{ $t('auth.email') }}
                <span class="text-red-500">*</span>
              </label>
              <UInput
                v-model="editForm.email"
                type="email"
                placeholder="user@example.com"
                size="lg"
                icon="i-lucide-mail"
                :disabled="editing"
                required
              />
            </div>

            <!-- Username -->
            <div class="space-y-2">
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300">
                {{ $t('auth.username') }}
                <span class="text-red-500">*</span>
              </label>
              <UInput
                v-model="editForm.username"
                placeholder="username"
                size="lg"
                icon="i-lucide-user"
                :disabled="editing"
                required
              />
            </div>

            <!-- Full Name -->
            <div class="space-y-2 md:col-span-2">
              <label class="block text-sm font-medium text-gray-700 dark:text-gray-300">
                {{ $t('auth.fullName') }}
              </label>
              <UInput
                v-model="editForm.full_name"
                placeholder="John Doe"
                size="lg"
                icon="i-lucide-user-circle"
                :disabled="editing"
              />
            </div>
          </div>

          <!-- Status Toggle -->
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300">
              {{ $t('users.status') }}
            </label>
            <div class="flex items-center gap-3 p-4 bg-gray-50 dark:bg-gray-900 rounded-lg">
              <UToggle v-model="editForm.is_active" :disabled="editing" size="lg" />
              <div>
                <p class="text-sm font-medium text-gray-900 dark:text-white">
                  {{ editForm.is_active ? $t('users.active') : $t('users.inactive') }}
                </p>
                <p class="text-xs text-gray-500 dark:text-gray-400">
                  {{
                    editForm.is_active
                      ? 'User can login and access the system'
                      : 'User account is disabled'
                  }}
                </p>
              </div>
            </div>
          </div>

          <!-- Actions -->
          <div class="flex justify-end gap-3 pt-6 border-t border-gray-200 dark:border-gray-800">
            <UButton
              type="button"
              variant="ghost"
              color="neutral"
              size="lg"
              :disabled="editing"
              @click="toggleMode"
            >
              {{ $t('common.cancel') }}
            </UButton>
            <UButton
              type="submit"
              icon="i-lucide-save"
              size="lg"
              :loading="editing"
            >
              {{ $t('common.save') }}
            </UButton>
          </div>
        </form>
      </UCard>
    </div>

    <div v-else class="text-center py-12">
      <p class="text-gray-500 dark:text-gray-400">
        {{ $t('users.userNotFound') || 'User not found' }}
      </p>
    </div>
  </div>
</template>
