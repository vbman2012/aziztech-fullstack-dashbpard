<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900 px-4">
    <UCard class="w-full max-w-md">
      <template #header>
        <div class="text-center">
          <h1 class="text-2xl font-bold text-gray-900 dark:text-white">
            Create Account
          </h1>
          <p class="mt-2 text-sm text-gray-600 dark:text-gray-400">
            Sign up to get started with PDF Services
          </p>
        </div>
      </template>

      <form @submit.prevent="handleRegister" class="space-y-4">
        <UFormGroup label="Email" name="email" required>
          <UInput
            v-model="form.email"
            type="email"
            placeholder="you@example.com"
            size="lg"
            :disabled="isLoading"
            autocomplete="email"
          />
        </UFormGroup>

        <UFormGroup label="Username" name="username" required>
          <UInput
            v-model="form.username"
            type="text"
            placeholder="johndoe"
            size="lg"
            :disabled="isLoading"
            autocomplete="username"
          />
        </UFormGroup>

        <UFormGroup label="Full Name" name="full_name">
          <UInput
            v-model="form.full_name"
            type="text"
            placeholder="John Doe"
            size="lg"
            :disabled="isLoading"
            autocomplete="name"
          />
        </UFormGroup>

        <UFormGroup label="Password" name="password" required>
          <UInput
            v-model="form.password"
            type="password"
            placeholder="••••••••"
            size="lg"
            :disabled="isLoading"
            autocomplete="new-password"
          />
        </UFormGroup>

        <UFormGroup label="Confirm Password" name="confirmPassword" required>
          <UInput
            v-model="confirmPassword"
            type="password"
            placeholder="••••••••"
            size="lg"
            :disabled="isLoading"
            autocomplete="new-password"
          />
        </UFormGroup>

        <UAlert
          v-if="error"
          color="red"
          variant="soft"
          :title="error"
          :close-button="{ icon: 'i-lucide-x', color: 'gray', variant: 'link' }"
          @close="error = null"
        />

        <UButton
          type="submit"
          block
          size="lg"
          :loading="isLoading"
          :disabled="!isFormValid"
        >
          Create Account
        </UButton>
      </form>

      <template #footer>
        <div class="text-center text-sm text-gray-600 dark:text-gray-400">
          Already have an account?
          <UButton
            to="/login"
            variant="link"
            :padded="false"
            class="text-primary"
          >
            Sign in
          </UButton>
        </div>
      </template>
    </UCard>
  </div>
</template>

<script setup lang="ts">
definePageMeta({
  middleware: 'auth',
  layout: false
})

useSeoMeta({
  title: 'Register',
  description: 'Create your PDF Services account'
})

const { register, isLoading } = useAuth()

const form = reactive({
  email: '',
  username: '',
  full_name: '',
  password: ''
})

const confirmPassword = ref('')
const error = ref<string | null>(null)

const isFormValid = computed(() => {
  return (
    form.email &&
    form.username &&
    form.password &&
    form.password === confirmPassword.value &&
    form.password.length >= 8
  )
})

const handleRegister = async () => {
  error.value = null

  if (form.password !== confirmPassword.value) {
    error.value = 'Passwords do not match'
    return
  }

  if (form.password.length < 8) {
    error.value = 'Password must be at least 8 characters'
    return
  }

  const result = await register(form)

  if (!result.success) {
    error.value = result.error || 'Registration failed'
  }
}
</script>
