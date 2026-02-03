<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useI18n, useApi, useToast, navigateTo, useSeoMeta, definePageMeta } from '#imports'
import type { UserCreate } from '~/types/api'

definePageMeta({
  middleware: 'auth',
  layout: 'dashboard'
})

const { t } = useI18n()

useSeoMeta({
  title: () => t('users.createUser'),
  description: () => t('users.createUser')
})

const { apiFetch } = useApi()
const toast = useToast()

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

    await navigateTo('/dashboard/users')
  } catch (error) {
    toast.add({
      title: t('errors.generic'),
      description: (error as any).data?.detail || t('errors.generic'),
      color: 'error'
    })
  } finally {
    creating.value = false
  }
}

const handleCancel = () => {
  navigateTo('/dashboard/users')
}
</script>

<template>
  <div class="max-w-8xl mx-auto">
    <!-- Header -->
    <div class="mb-8">
      <div class="flex items-center gap-3 mb-4">
        <UButton
          icon="i-lucide-arrow-left"
          variant="ghost"
          color="neutral"
          size="sm"
          @click="handleCancel"
        />
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
          {{ $t('users.createUser') }}
        </h1>
      </div>
      <p class="text-gray-600 dark:text-gray-400">
        {{ $t('users.createUserDescription') || 'Create a new user account' }}
      </p>
    </div>

    <!-- Form Card -->
    <UCard>
      <form class="space-y-6" @submit.prevent="handleCreateUser">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <!-- Email -->
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300">
              {{ $t('auth.email') }}
              <span class="text-red-500">*</span>
            </label>
            <UInput
              v-model="newUser.email"
              type="email"
              placeholder="user@example.com"
              size="lg"
              icon="i-lucide-mail"
              :disabled="creating"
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
              v-model="newUser.username"
              placeholder="username"
              size="lg"
              icon="i-lucide-user"
              :disabled="creating"
              required
            />
          </div>

          <!-- Full Name -->
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300">
              {{ $t('auth.fullName') }}
            </label>
            <UInput
              v-model="newUser.full_name"
              placeholder="John Doe"
              size="lg"
              icon="i-lucide-user-circle"
              :disabled="creating"
            />
          </div>

          <!-- Password -->
          <div class="space-y-2">
            <label class="block text-sm font-medium text-gray-700 dark:text-gray-300">
              {{ $t('auth.password') }}
              <span class="text-red-500">*</span>
            </label>
            <UInput
              v-model="newUser.password"
              type="password"
              placeholder="••••••••"
              size="lg"
              icon="i-lucide-lock"
              :disabled="creating"
              required
            />
          </div>
        </div>

        <!-- Status Toggle -->
        <div class="space-y-2">
          <label class="block text-sm font-medium text-gray-700 dark:text-gray-300">
            {{ $t('users.status') }}
          </label>
          <div class="flex items-center gap-3 p-4 bg-gray-50 dark:bg-gray-900 rounded-lg">
            <UToggle v-model="newUser.is_active" :disabled="creating" size="lg" />
            <div>
              <p class="text-sm font-medium text-gray-900 dark:text-white">
                {{ newUser.is_active ? $t('users.active') : $t('users.inactive') }}
              </p>
              <p class="text-xs text-gray-500 dark:text-gray-400">
                {{
                  newUser.is_active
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
            :disabled="creating"
            @click="handleCancel"
          >
            {{ $t('common.cancel') }}
          </UButton>
          <UButton
            type="submit"
            icon="i-lucide-user-plus"
            size="lg"
            :loading="creating"
          >
            {{ $t('common.create') }}
          </UButton>
        </div>
      </form>
    </UCard>
  </div>
</template>
