<template>
  <div class="min-h-screen flex">
    <!-- Language Switcher - Fixed Position -->
    <div class="fixed top-4 end-4 z-50">
      <LanguageSwitcher />
    </div>

    <!-- Left side - Login Form -->
    <div class="flex-1 flex items-center justify-center px-4 sm:px-6 lg:px-8 bg-white dark:bg-gray-950">
      <div class="w-full max-w-md space-y-8">
        <!-- Logo and Header -->
        <div class="text-center">
          <div class="flex justify-center mb-6">
            <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center shadow-lg">
              <UIcon name="i-lucide-file-text" class="w-6 h-6 text-white" />
            </div>
          </div>
          <h2 class="text-3xl font-bold tracking-tight text-gray-900 dark:text-white">
            {{ $t('auth.welcomeBack') }}
          </h2>
          <p class="mt-2 text-sm text-gray-600 dark:text-gray-400">
            {{ $t('auth.signInMessage') }}
          </p>
        </div>

        <!-- Login Form -->
        <UCard
          :ui="{
            base: 'overflow-hidden',
            background: 'bg-white dark:bg-gray-900',
            ring: 'ring-1 ring-gray-200 dark:ring-gray-800',
            rounded: 'rounded-2xl',
            shadow: 'shadow-xl',
            body: {
              base: '',
              padding: 'p-8 sm:p-10'
            }
          }"
        >
          <form @submit.prevent="handleLogin" class="space-y-5">
            <!-- Username/Email Input -->
            <div class="space-y-2 w-full">
              <label
                for="username"
                class="block text-sm font-medium text-gray-700 dark:text-gray-300"
              >
                {{ $t('auth.usernameOrEmail') }}
                <span class="text-red-500">*</span>
              </label>
              <UInput
                id="username"
                v-model="form.username"
                name="username"
                type="text"
                placeholder="admin@pdfservices.com"
                size="xl"
                :disabled="isLoading"
                autocomplete="username"
                icon="i-lucide-user"
                class="w-full"
                :ui="{
                  base: 'relative w-full block',
                  rounded: 'rounded-lg',
                  placeholder: 'placeholder-gray-400 dark:placeholder-gray-500',
                  size: {
                    xl: 'text-base h-12'
                  },
                  padding: {
                    xl: 'px-4 py-3'
                  },
                  icon: {
                    leading: {
                      wrapper: 'absolute inset-y-0 start-0 flex items-center',
                      padding: {
                        xl: 'ps-12'
                      },
                      pointer: '',
                      base: 'flex-shrink-0 text-gray-400 dark:text-gray-500 ms-3.5 w-5 h-5'
                    },
                    trailing: {
                      wrapper: 'absolute inset-y-0 end-0 flex items-center',
                      padding: {
                        xl: 'pe-3'
                      }
                    }
                  }
                }"
                @input="errors.username = ''"
              />
              <p v-if="errors.username" class="text-sm text-red-500 dark:text-red-400">
                {{ errors.username }}
              </p>
            </div>

            <!-- Password Input -->
            <div class="space-y-2 w-full">
              <label
                for="password"
                class="block text-sm font-medium text-gray-700 dark:text-gray-300"
              >
                {{ $t('auth.password') }}
                <span class="text-red-500">*</span>
              </label>
              <UInput
                id="password"
                v-model="form.password"
                name="password"
                :type="showPassword ? 'text' : 'password'"
                placeholder="Enter your password"
                size="xl"
                :disabled="isLoading"
                autocomplete="current-password"
                icon="i-lucide-lock"
                class="w-full"
                :ui="{
                  base: 'relative w-full block',
                  rounded: 'rounded-lg',
                  placeholder: 'placeholder-gray-400 dark:placeholder-gray-500',
                  size: {
                    xl: 'text-base h-12'
                  },
                  padding: {
                    xl: 'px-4 py-3'
                  },
                  icon: {
                    leading: {
                      wrapper: 'absolute inset-y-0 start-0 flex items-center',
                      padding: {
                        xl: 'ps-12'
                      },
                      pointer: '',
                      base: 'flex-shrink-0 text-gray-400 dark:text-gray-500 ms-3.5 w-5 h-5'
                    },
                    trailing: {
                      wrapper: 'absolute inset-y-0 end-0 flex items-center',
                      padding: {
                        xl: 'pe-3'
                      }
                    }
                  }
                }"
                @input="errors.password = ''"
              >
                <template #trailing>
                  <UButton
                    :icon="showPassword ? 'i-lucide-eye-off' : 'i-lucide-eye'"
                    color="gray"
                    variant="ghost"
                    size="sm"
                    :padded="false"
                    class="hover:bg-transparent"
                    @click="showPassword = !showPassword"
                  />
                </template>
              </UInput>
              <p v-if="errors.password" class="text-sm text-red-500 dark:text-red-400">
                {{ errors.password }}
              </p>
            </div>

            <!-- Remember Me & Forgot Password -->
            <div class="flex items-center justify-between pt-1">
              <UCheckbox
                v-model="rememberMe"
                :label="$t('auth.rememberMe')"
                :ui="{
                  label: 'text-sm font-medium text-gray-700 dark:text-gray-300'
                }"
              />
              <UButton
                variant="link"
                color="primary"
                :padded="false"
                size="sm"
                disabled
                class="text-sm font-medium"
              >
                {{ $t('auth.forgotPassword') }}
              </UButton>
            </div>

            <!-- Error Alert -->
            <UAlert
              v-if="error"
              color="red"
              variant="soft"
              icon="i-lucide-alert-circle"
              :title="error"
              :close-button="{ icon: 'i-lucide-x', color: 'gray', variant: 'ghost' }"
              :ui="{
                rounded: 'rounded-lg',
                padding: 'p-4'
              }"
              @close="error = null"
            />

            <!-- Submit Button -->
            <UButton
              type="submit"
              block
              size="xl"
              :loading="isLoading"
              :disabled="!canSubmit"
              icon="i-lucide-log-in"
              :ui="{
                rounded: 'rounded-lg',
                padding: {
                  xl: 'px-6 py-3.5'
                },
                font: 'font-semibold',
                size: {
                  xl: 'text-base'
                }
              }"
              class="shadow-lg shadow-primary-500/20 hover:shadow-xl hover:shadow-primary-500/30 transition-all duration-200"
            >
              {{ $t('auth.login') }}
            </UButton>
          </form>

          <!-- Divider -->
          <div class="relative my-8">
            <div class="absolute inset-0 flex items-center">
              <div class="w-full border-t border-gray-200 dark:border-gray-800" />
            </div>
            <div class="relative flex justify-center text-sm">
              <span class="px-2 bg-white dark:bg-gray-900 text-gray-500">
                {{ $t('auth.continueWith') }}
              </span>
            </div>
          </div>

          <!-- Social Login (Placeholder) -->
          <div class="grid grid-cols-2 gap-4">
            <UButton
              color="gray"
              variant="outline"
              block
              size="lg"
              icon="i-simple-icons-google"
              disabled
              :ui="{
                rounded: 'rounded-lg',
                padding: {
                  lg: 'px-4 py-3'
                },
                font: 'font-medium'
              }"
            >
              {{ $t('auth.google') }}
            </UButton>
            <UButton
              color="gray"
              variant="outline"
              block
              size="lg"
              icon="i-simple-icons-github"
              disabled
              :ui="{
                rounded: 'rounded-lg',
                padding: {
                  lg: 'px-4 py-3'
                },
                font: 'font-medium'
              }"
            >
              {{ $t('auth.github') }}
            </UButton>
          </div>
        </UCard>

        <!-- Sign Up Link -->
        <div class="text-center pt-2">
          <p class="text-sm text-gray-600 dark:text-gray-400">
            {{ $t('auth.dontHaveAccount') }}
            <UButton
              to="/register"
              variant="link"
              :padded="false"
              class="font-semibold text-primary-600 hover:text-primary-700 dark:text-primary-400 dark:hover:text-primary-300"
            >
              {{ $t('auth.signUpForFree') }}
            </UButton>
          </p>
        </div>

        <!-- Footer -->
        <div class="text-center text-xs text-gray-500 dark:text-gray-600 pt-4">
          <p>{{ $t('footer.copyright', { year: new Date().getFullYear() }) }}</p>
        </div>
      </div>
    </div>

    <!-- Right side - Hero Section (Hidden on mobile) -->
    <div class="hidden lg:flex lg:flex-1 bg-gradient-to-br from-primary-600 via-primary-700 to-primary-800 relative overflow-hidden">
      <!-- Background Pattern -->
      <div class="absolute inset-0 opacity-10">
        <div class="absolute inset-0" style="background-image: url('data:image/svg+xml,%3Csvg width=&quot;60&quot; height=&quot;60&quot; viewBox=&quot;0 0 60 60&quot; xmlns=&quot;http://www.w3.org/2000/svg&quot;%3E%3Cg fill=&quot;none&quot; fill-rule=&quot;evenodd&quot;%3E%3Cg fill=&quot;%23ffffff&quot; fill-opacity=&quot;1&quot;%3E%3Cpath d=&quot;M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z&quot;/%3E%3C/g%3E%3C/g%3E%3C/svg%3E')" />
      </div>

      <!-- Content -->
      <div class="relative flex flex-col justify-center items-center text-center px-12 text-white z-10">
        <UIcon name="i-lucide-file-text" class="w-24 h-24 mb-8 opacity-90" />
        <h1 class="text-4xl font-bold mb-4">
          {{ $t('hero.title') }}
        </h1>
        <p class="text-xl text-primary-100 max-w-md mb-8">
          {{ $t('hero.subtitle') }}
        </p>
        <div class="grid grid-cols-2 gap-6 text-left max-w-lg">
          <div class="flex items-start space-x-3">
            <UIcon name="i-lucide-shield-check" class="w-6 h-6 mt-1 text-primary-200" />
            <div>
              <h3 class="font-semibold mb-1">{{ $t('hero.features.secure.title') }}</h3>
              <p class="text-sm text-primary-100">{{ $t('hero.features.secure.description') }}</p>
            </div>
          </div>
          <div class="flex items-start space-x-3">
            <UIcon name="i-lucide-zap" class="w-6 h-6 mt-1 text-primary-200" />
            <div>
              <h3 class="font-semibold mb-1">{{ $t('hero.features.fast.title') }}</h3>
              <p class="text-sm text-primary-100">{{ $t('hero.features.fast.description') }}</p>
            </div>
          </div>
          <div class="flex items-start space-x-3">
            <UIcon name="i-lucide-users" class="w-6 h-6 mt-1 text-primary-200" />
            <div>
              <h3 class="font-semibold mb-1">{{ $t('hero.features.collaboration.title') }}</h3>
              <p class="text-sm text-primary-100">{{ $t('hero.features.collaboration.description') }}</p>
            </div>
          </div>
          <div class="flex items-start space-x-3">
            <UIcon name="i-lucide-globe" class="w-6 h-6 mt-1 text-primary-200" />
            <div>
              <h3 class="font-semibold mb-1">{{ $t('hero.features.access.title') }}</h3>
              <p class="text-sm text-primary-100">{{ $t('hero.features.access.description') }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const { t } = useI18n()

definePageMeta({
  middleware: 'auth',
  layout: false
})

useSeoMeta({
  title: t('auth.login') + ' - ' + t('common.appName'),
  description: t('auth.signInMessage')
})

const { login, isLoading } = useAuth()

const form = reactive({
  username: '',
  password: ''
})

const errors = reactive({
  username: '',
  password: ''
})

const error = ref<string | null>(null)
const showPassword = ref(false)
const rememberMe = ref(false)

const canSubmit = computed(() => {
  return form.username.trim().length > 0 && form.password.length > 0 && !isLoading.value
})

const validateForm = () => {
  let isValid = true

  // Reset errors
  errors.username = ''
  errors.password = ''

  // Validate username
  if (!form.username.trim()) {
    errors.username = t('auth.fieldRequired')
    isValid = false
  }

  // Validate password
  if (!form.password) {
    errors.password = t('auth.fieldRequired')
    isValid = false
  } else if (form.password.length < 8) {
    errors.password = t('auth.passwordMinLength')
    isValid = false
  }

  return isValid
}

const handleLogin = async () => {
  // Reset error
  error.value = null

  // Validate form
  if (!validateForm()) {
    return
  }

  // Attempt login
  const result = await login(form)

  if (!result.success) {
    error.value = result.error || t('auth.invalidCredentials')
  }
}

// Auto-focus username field on mount
onMounted(() => {
  const usernameInput = document.querySelector('input[name="username"]') as HTMLInputElement
  if (usernameInput) {
    usernameInput.focus()
  }
})
</script>
