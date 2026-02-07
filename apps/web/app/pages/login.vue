<script setup lang="ts">
definePageMeta({
  middleware: 'auth',
  layout: false
})

const { t } = useI18n()
const { login, verify2FA, isLoading } = useAuth()

useSeoMeta({
  title: `${t('auth.login')} - ${t('common.appName')}`,
  description: t('auth.signInMessage')
})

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

// 2FA state
const show2FAModal = ref(false)
const tempToken = ref('')
const totpCode = ref('')
const is2FAVerifying = ref(false)
const twoFAError = ref<string | null>(null)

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

  if (result.requires2FA) {
    // Show 2FA modal
    tempToken.value = result.tempToken || ''
    totpCode.value = ''
    twoFAError.value = null
    show2FAModal.value = true
    return
  }

  if (!result.success) {
    error.value = result.error || t('auth.invalidCredentials')
  }
}

// Handle 2FA verification
const handle2FAVerify = async () => {
  if (totpCode.value.length !== 6) {
    return
  }

  is2FAVerifying.value = true
  twoFAError.value = null

  const result = await verify2FA(tempToken.value, totpCode.value)

  if (!result.success) {
    twoFAError.value = result.error || t('auth.invalid2FACode')
    is2FAVerifying.value = false
    return
  }

  is2FAVerifying.value = false
  show2FAModal.value = false
}

// Cancel 2FA and go back to login
const cancel2FA = () => {
  show2FAModal.value = false
  tempToken.value = ''
  totpCode.value = ''
  twoFAError.value = null
}

// Auto-focus username field on mount
onMounted(() => {
  const usernameInput = document.querySelector('input[name="username"]') as HTMLInputElement
  if (usernameInput) {
    usernameInput.focus()
  }
})
</script>

<template>
  <div class="min-h-screen flex">
    <!-- Language Switcher - Fixed Position -->
    <div class="fixed top-4 end-4 z-50">
      <LanguageSwitcher />
    </div>

    <!-- Left side - Login Form -->
    <div
      class="flex-1 flex items-center justify-center px-4 sm:px-6 lg:px-8 py-8 sm:py-12 bg-white dark:bg-gray-950"
    >
      <div class="w-full max-w-md space-y-6 sm:space-y-8">
        <!-- Logo and Header -->
        <div class="text-center">
          <div class="flex justify-center mb-4 sm:mb-6">
            <div
              class="w-12 h-12 sm:w-14 sm:h-14 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center shadow-lg"
            >
              <UIcon name="i-lucide-file-text" class="w-6 h-6 sm:w-7 sm:h-7 text-white" />
            </div>
          </div>
          <h2 class="text-2xl sm:text-3xl font-bold tracking-tight text-gray-900 dark:text-white">
            {{ $t('auth.welcomeBack') }}
          </h2>
          <p class="mt-2 text-sm sm:text-base text-gray-600 dark:text-gray-400">
            {{ $t('auth.signInMessage') }}
          </p>
        </div>

        <!-- Login Form -->
        <UCard
          class="overflow-hidden bg-white dark:bg-gray-900 ring-1 ring-gray-200 dark:ring-gray-800 rounded-2xl shadow-xl"
        >
          <form class="space-y-6 p-6 sm:p-8 md:p-10" @submit.prevent="handleLogin">
            <!-- Username/Email Input -->
            <div class="space-y-2 w-full">
              <label
                for="username"
                class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5"
              >
                {{ $t('auth.usernameOrEmail') }}
                <span class="text-red-500">*</span>
              </label>
              <div class="relative">
                <UIcon
                  name="i-lucide-user"
                  class="absolute start-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400 dark:text-gray-500 pointer-events-none z-10"
                />
                <UInput
                  id="username"
                  v-model="form.username"
                  name="username"
                  type="text"
                  placeholder="admin@pdfservices.com"
                  size="xl"
                  :disabled="isLoading"
                  autocomplete="username"
                  class="w-full [&>input]:ps-12 [&>input]:pe-4 [&>input]:py-3 [&>input]:rounded-lg [&>input]:placeholder-gray-400 dark:[&>input]:placeholder-gray-500"
                  :ui="{
                    base: 'relative w-full'
                  }"
                  @input="errors.username = ''"
                />
              </div>
              <p v-if="errors.username" class="text-sm text-red-500 dark:text-red-400 mt-1.5">
                {{ errors.username }}
              </p>
            </div>

            <!-- Password Input -->
            <div class="space-y-2 w-full">
              <label
                for="password"
                class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5"
              >
                {{ $t('auth.password') }}
                <span class="text-red-500">*</span>
              </label>
              <div class="relative">
                <UIcon
                  name="i-lucide-lock"
                  class="absolute start-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400 dark:text-gray-500 pointer-events-none z-10"
                />
                <UInput
                  id="password"
                  v-model="form.password"
                  name="password"
                  :type="showPassword ? 'text' : 'password'"
                  placeholder="Enter your password"
                  size="xl"
                  :disabled="isLoading"
                  autocomplete="current-password"
                  class="w-full [&>input]:ps-12 [&>input]:pe-12 [&>input]:py-3 [&>input]:rounded-lg [&>input]:placeholder-gray-400 dark:[&>input]:placeholder-gray-500"
                  :ui="{
                    base: 'relative w-full'
                  }"
                  @input="errors.password = ''"
                >
                  <template #trailing>
                    <UButton
                      :icon="showPassword ? 'i-lucide-eye-off' : 'i-lucide-eye'"
                      color="neutral"
                      variant="ghost"
                      size="sm"
                      :padded="false"
                      class="hover:bg-transparent -me-2"
                      @click="showPassword = !showPassword"
                    />
                  </template>
                </UInput>
              </div>
              <p v-if="errors.password" class="text-sm text-red-500 dark:text-red-400 mt-1.5">
                {{ errors.password }}
              </p>
            </div>

            <!-- Remember Me & Forgot Password -->
            <div
              class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 sm:gap-0 pt-1"
            >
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
                class="text-sm font-medium self-start sm:self-auto"
              >
                {{ $t('auth.forgotPassword') }}
              </UButton>
            </div>

            <!-- Error Alert -->
            <UAlert
              v-if="error"
              color="error"
              variant="soft"
              icon="i-lucide-alert-circle"
              :title="error"
              :close-button="{ icon: 'i-lucide-x', color: 'neutral', variant: 'ghost' }"
              class="rounded-lg"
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
              class="rounded-lg font-semibold shadow-lg shadow-primary-500/20 hover:shadow-xl hover:shadow-primary-500/30 transition-all duration-200 px-6 py-3.5"
            >
              {{ $t('auth.login') }}
            </UButton>
          </form>

          <!-- Divider -->
          <div class="relative px-6 sm:px-8 md:px-10">
            <div class="relative my-6">
              <div class="absolute inset-0 flex items-center">
                <div class="w-full border-t border-gray-200 dark:border-gray-800" />
              </div>
              <div class="relative flex justify-center text-sm">
                <span class="px-4 bg-white dark:bg-gray-900 text-gray-500">
                  {{ $t('auth.continueWith') }}
                </span>
              </div>
            </div>

            <!-- Social Login (Placeholder) -->
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 sm:gap-4 pb-6 sm:pb-8 md:pb-10">
              <UButton
                color="neutral"
                variant="outline"
                block
                size="lg"
                icon="i-simple-icons-google"
                disabled
                class="rounded-lg font-medium px-4 py-3"
              >
                {{ $t('auth.google') }}
              </UButton>
              <UButton
                color="neutral"
                variant="outline"
                block
                size="lg"
                icon="i-simple-icons-github"
                disabled
                class="rounded-lg font-medium px-4 py-3"
              >
                {{ $t('auth.github') }}
              </UButton>
            </div>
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
    <div
      class="hidden lg:flex lg:flex-1 bg-gradient-to-br from-primary-600 via-primary-700 to-primary-800 relative overflow-hidden"
    >
      <!-- Background Pattern -->
      <div class="absolute inset-0 opacity-10">
        <div
          class="absolute inset-0"
          style="
            background-image: url('data:image/svg+xml,%3Csvg width=&quot;60&quot; height=&quot;60&quot; viewBox=&quot;0 0 60 60&quot; xmlns=&quot;http://www.w3.org/2000/svg&quot;%3E%3Cg fill=&quot;none&quot; fill-rule=&quot;evenodd&quot;%3E%3Cg fill=&quot;%23ffffff&quot; fill-opacity=&quot;1&quot;%3E%3Cpath d=&quot;M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z&quot;/%3E%3C/g%3E%3C/g%3E%3C/svg%3E');
          "
        />
      </div>

      <!-- Content -->
      <div
        class="relative flex flex-col justify-center items-center text-center px-12 text-white z-10"
      >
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
              <h3 class="font-semibold mb-1">
                {{ $t('hero.features.secure.title') }}
              </h3>
              <p class="text-sm text-primary-100">
                {{ $t('hero.features.secure.description') }}
              </p>
            </div>
          </div>
          <div class="flex items-start space-x-3">
            <UIcon name="i-lucide-zap" class="w-6 h-6 mt-1 text-primary-200" />
            <div>
              <h3 class="font-semibold mb-1">
                {{ $t('hero.features.fast.title') }}
              </h3>
              <p class="text-sm text-primary-100">
                {{ $t('hero.features.fast.description') }}
              </p>
            </div>
          </div>
          <div class="flex items-start space-x-3">
            <UIcon name="i-lucide-users" class="w-6 h-6 mt-1 text-primary-200" />
            <div>
              <h3 class="font-semibold mb-1">
                {{ $t('hero.features.collaboration.title') }}
              </h3>
              <p class="text-sm text-primary-100">
                {{ $t('hero.features.collaboration.description') }}
              </p>
            </div>
          </div>
          <div class="flex items-start space-x-3">
            <UIcon name="i-lucide-globe" class="w-6 h-6 mt-1 text-primary-200" />
            <div>
              <h3 class="font-semibold mb-1">
                {{ $t('hero.features.access.title') }}
              </h3>
              <p class="text-sm text-primary-100">
                {{ $t('hero.features.access.description') }}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 2FA Verification Modal -->
    <UModal v-model:open="show2FAModal" :title="$t('auth.twoFactorTitle')">
      <template #content>
        <div class="p-6 space-y-6">
          <!-- Header -->
          <div class="text-center">
            <div
              class="mx-auto w-16 h-16 bg-primary-100 dark:bg-primary-900/30 rounded-full flex items-center justify-center mb-4"
            >
              <UIcon name="i-lucide-smartphone" class="w-8 h-8 text-primary" />
            </div>
            <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
              {{ $t('auth.twoFactorRequired') }}
            </h3>
            <p class="text-sm text-gray-500">
              {{ $t('auth.twoFactorMessage') }}
            </p>
          </div>

          <!-- Error Message -->
          <div
            v-if="twoFAError"
            class="p-4 bg-error-50 dark:bg-error-900/20 border border-error-200 dark:border-error-800 rounded-lg"
          >
            <div class="flex items-center gap-3">
              <UIcon name="i-lucide-alert-circle" class="w-5 h-5 text-error flex-shrink-0" />
              <p class="text-sm text-error-700 dark:text-error-300">{{ twoFAError }}</p>
            </div>
          </div>

          <!-- Code Input -->
          <div class="max-w-xs mx-auto">
            <label
              class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2 text-center"
            >
              {{ $t('auth.enterCode') }}
            </label>
            <UInput
              v-model="totpCode"
              size="xl"
              class="text-center font-mono text-2xl tracking-[0.5em]"
              placeholder="000000"
              maxlength="6"
              :disabled="is2FAVerifying"
              autofocus
              @keyup.enter="handle2FAVerify"
            />
          </div>

          <!-- Help Text -->
          <p class="text-xs text-gray-400 text-center">
            {{ $t('auth.twoFactorHelp') }}
          </p>
        </div>
      </template>

      <template #footer>
        <div class="flex justify-between gap-3">
          <UButton variant="ghost" color="neutral" @click="cancel2FA">
            {{ $t('common.back') }}
          </UButton>
          <UButton
            color="primary"
            :loading="is2FAVerifying"
            :disabled="totpCode.length !== 6"
            @click="handle2FAVerify"
          >
            {{ $t('auth.verify') }}
          </UButton>
        </div>
      </template>
    </UModal>
  </div>
</template>
