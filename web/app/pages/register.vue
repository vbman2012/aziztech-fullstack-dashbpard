<template>
  <div class="min-h-screen flex">
    <!-- Language Switcher - Fixed Position -->
    <div class="fixed top-4 end-4 z-50">
      <LanguageSwitcher />
    </div>

    <!-- Left side - Registration Form -->
    <div class="flex-1 flex items-center justify-center px-4 sm:px-6 lg:px-8 bg-white dark:bg-gray-950">
      <div class="w-full max-w-md space-y-8 py-12">
        <!-- Logo and Header -->
        <div class="text-center">
          <div class="flex justify-center mb-6">
            <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center shadow-lg">
              <UIcon name="i-lucide-file-text" class="w-6 h-6 text-white" />
            </div>
          </div>
          <h2 class="text-3xl font-bold tracking-tight text-gray-900 dark:text-white">
            Create Account
          </h2>
          <p class="mt-2 text-sm text-gray-600 dark:text-gray-400">
            Sign up to get started with PDF Services
          </p>
        </div>

        <!-- Registration Form Card -->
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
          <form @submit.prevent="handleRegister" class="space-y-5">
            <!-- Email Input -->
            <div class="space-y-2 w-full">
              <label
                for="email"
                class="block text-sm font-medium text-gray-700 dark:text-gray-300"
              >
                Email Address
                <span class="text-red-500">*</span>
              </label>
              <UInput
                id="email"
                v-model="form.email"
                name="email"
                type="email"
                placeholder="you@example.com"
                size="xl"
                :disabled="isLoading"
                autocomplete="email"
                icon="i-lucide-mail"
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
                    }
                  }
                }"
                @input="errors.email = ''"
              />
              <p v-if="errors.email" class="text-sm text-red-500 dark:text-red-400">
                {{ errors.email }}
              </p>
            </div>

            <!-- Username Input -->
            <div class="space-y-2 w-full">
              <label
                for="username"
                class="block text-sm font-medium text-gray-700 dark:text-gray-300"
              >
                Username
                <span class="text-red-500">*</span>
              </label>
              <UInput
                id="username"
                v-model="form.username"
                name="username"
                type="text"
                placeholder="johndoe"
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
                    }
                  }
                }"
                @input="errors.username = ''"
              />
              <p v-if="errors.username" class="text-sm text-red-500 dark:text-red-400">
                {{ errors.username }}
              </p>
            </div>

            <!-- Full Name Input -->
            <div class="space-y-2 w-full">
              <label
                for="full_name"
                class="block text-sm font-medium text-gray-700 dark:text-gray-300"
              >
                Full Name
              </label>
              <UInput
                id="full_name"
                v-model="form.full_name"
                name="full_name"
                type="text"
                placeholder="John Doe"
                size="xl"
                :disabled="isLoading"
                autocomplete="name"
                icon="i-lucide-user-circle"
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
                    }
                  }
                }"
              />
            </div>

            <!-- Password Input -->
            <div class="space-y-2 w-full">
              <label
                for="password"
                class="block text-sm font-medium text-gray-700 dark:text-gray-300"
              >
                Password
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
                autocomplete="new-password"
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

              <!-- Password Strength Indicator -->
              <div v-if="form.password" class="space-y-2">
                <div class="flex items-center gap-2">
                  <div class="flex-1 h-1.5 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
                    <div
                      class="h-full transition-all duration-300"
                      :class="passwordStrengthColor"
                      :style="{ width: `${passwordStrengthPercent}%` }"
                    />
                  </div>
                  <span class="text-xs font-medium" :class="passwordStrengthTextColor">
                    {{ passwordStrengthText }}
                  </span>
                </div>
                <p class="text-xs text-gray-500 dark:text-gray-400">
                  Use 8+ characters with a mix of letters, numbers & symbols
                </p>
              </div>

              <p v-if="errors.password" class="text-sm text-red-500 dark:text-red-400">
                {{ errors.password }}
              </p>
            </div>

            <!-- Confirm Password Input -->
            <div class="space-y-2 w-full">
              <label
                for="confirmPassword"
                class="block text-sm font-medium text-gray-700 dark:text-gray-300"
              >
                Confirm Password
                <span class="text-red-500">*</span>
              </label>
              <UInput
                id="confirmPassword"
                v-model="confirmPassword"
                name="confirmPassword"
                :type="showConfirmPassword ? 'text' : 'password'"
                placeholder="Confirm your password"
                size="xl"
                :disabled="isLoading"
                autocomplete="new-password"
                icon="i-lucide-lock-keyhole"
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
                @input="errors.confirmPassword = ''"
              >
                <template #trailing>
                  <UButton
                    :icon="showConfirmPassword ? 'i-lucide-eye-off' : 'i-lucide-eye'"
                    color="gray"
                    variant="ghost"
                    size="sm"
                    :padded="false"
                    class="hover:bg-transparent"
                    @click="showConfirmPassword = !showConfirmPassword"
                  />
                </template>
              </UInput>
              <p v-if="errors.confirmPassword" class="text-sm text-red-500 dark:text-red-400">
                {{ errors.confirmPassword }}
              </p>
            </div>

            <!-- Terms & Conditions -->
            <div class="pt-1">
              <UCheckbox
                v-model="acceptTerms"
                :ui="{
                  label: 'text-sm text-gray-600 dark:text-gray-400'
                }"
              >
                <template #label>
                  <span class="text-sm text-gray-600 dark:text-gray-400">
                    I agree to the
                    <UButton
                      variant="link"
                      color="primary"
                      :padded="false"
                      size="sm"
                      disabled
                      class="text-sm font-medium"
                    >
                      Terms & Conditions
                    </UButton>
                    and
                    <UButton
                      variant="link"
                      color="primary"
                      :padded="false"
                      size="sm"
                      disabled
                      class="text-sm font-medium"
                    >
                      Privacy Policy
                    </UButton>
                  </span>
                </template>
              </UCheckbox>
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
              :disabled="!isFormValid"
              icon="i-lucide-user-plus"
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
              Create Account
            </UButton>
          </form>

          <!-- Divider -->
          <div class="relative my-8">
            <div class="absolute inset-0 flex items-center">
              <div class="w-full border-t border-gray-200 dark:border-gray-800" />
            </div>
            <div class="relative flex justify-center text-sm">
              <span class="px-2 bg-white dark:bg-gray-900 text-gray-500">
                Or continue with
              </span>
            </div>
          </div>

          <!-- Social Registration (Placeholder) -->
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
              Google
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
              GitHub
            </UButton>
          </div>

          <!-- Sign In Link -->
          <div class="mt-8 text-center">
            <span class="text-sm text-gray-600 dark:text-gray-400">
              Already have an account?
              <UButton
                to="/login"
                variant="link"
                color="primary"
                :padded="false"
                size="sm"
                class="text-sm font-semibold"
              >
                Sign in
              </UButton>
            </span>
          </div>
        </UCard>
      </div>
    </div>

    <!-- Right side - Hero Section (Hidden on mobile) -->
    <div class="hidden lg:flex lg:flex-1 bg-gradient-to-br from-primary-500 via-primary-600 to-primary-700 relative overflow-hidden">
      <!-- Background Pattern -->
      <div class="absolute inset-0 opacity-10">
        <div class="absolute inset-0" style="background-image: radial-gradient(circle at 1px 1px, white 1px, transparent 0); background-size: 40px 40px;"></div>
      </div>

      <!-- Content -->
      <div class="relative z-10 flex flex-col items-center justify-center px-12 text-white">
        <div class="max-w-md space-y-8 text-center">
          <!-- Icon -->
          <div class="flex justify-center">
            <div class="w-20 h-20 rounded-2xl bg-white/10 backdrop-blur-sm flex items-center justify-center shadow-2xl">
              <UIcon name="i-lucide-sparkles" class="w-10 h-10 text-white" />
            </div>
          </div>

          <!-- Heading -->
          <div class="space-y-4">
            <h2 class="text-4xl font-bold leading-tight">
              Start Your PDF Journey
            </h2>
            <p class="text-lg text-primary-100 leading-relaxed">
              Join thousands of users who trust PDF Services for their document management needs. Create, edit, and manage PDFs effortlessly.
            </p>
          </div>

          <!-- Features -->
          <div class="space-y-4 pt-4">
            <div class="flex items-center gap-3 text-left">
              <div class="w-10 h-10 rounded-lg bg-white/10 backdrop-blur-sm flex items-center justify-center flex-shrink-0">
                <UIcon name="i-lucide-shield-check" class="w-5 h-5" />
              </div>
              <div>
                <p class="font-semibold">Secure & Private</p>
                <p class="text-sm text-primary-100">Your documents are encrypted end-to-end</p>
              </div>
            </div>
            <div class="flex items-center gap-3 text-left">
              <div class="w-10 h-10 rounded-lg bg-white/10 backdrop-blur-sm flex items-center justify-center flex-shrink-0">
                <UIcon name="i-lucide-zap" class="w-5 h-5" />
              </div>
              <div>
                <p class="font-semibold">Lightning Fast</p>
                <p class="text-sm text-primary-100">Process documents in seconds</p>
              </div>
            </div>
            <div class="flex items-center gap-3 text-left">
              <div class="w-10 h-10 rounded-lg bg-white/10 backdrop-blur-sm flex items-center justify-center flex-shrink-0">
                <UIcon name="i-lucide-globe" class="w-5 h-5" />
              </div>
              <div>
                <p class="font-semibold">Access Anywhere</p>
                <p class="text-sm text-primary-100">Work from any device, anytime</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Decorative Elements -->
      <div class="absolute top-20 right-20 w-32 h-32 bg-white/5 rounded-full blur-3xl"></div>
      <div class="absolute bottom-20 left-20 w-40 h-40 bg-white/5 rounded-full blur-3xl"></div>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({
  middleware: 'auth',
  layout: false
})

useSeoMeta({
  title: 'Register - Create Account',
  description: 'Create your PDF Services account and start managing your documents'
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
const showPassword = ref(false)
const showConfirmPassword = ref(false)
const acceptTerms = ref(false)

const errors = reactive({
  email: '',
  username: '',
  password: '',
  confirmPassword: ''
})

// Password strength calculation
const passwordStrength = computed(() => {
  const password = form.password
  let strength = 0

  if (password.length >= 8) strength += 1
  if (password.length >= 12) strength += 1
  if (/[a-z]/.test(password) && /[A-Z]/.test(password)) strength += 1
  if (/\d/.test(password)) strength += 1
  if (/[^a-zA-Z0-9]/.test(password)) strength += 1

  return strength
})

const passwordStrengthPercent = computed(() => {
  return (passwordStrength.value / 5) * 100
})

const passwordStrengthText = computed(() => {
  const strength = passwordStrength.value
  if (strength === 0) return 'Too weak'
  if (strength <= 2) return 'Weak'
  if (strength === 3) return 'Fair'
  if (strength === 4) return 'Good'
  return 'Strong'
})

const passwordStrengthColor = computed(() => {
  const strength = passwordStrength.value
  if (strength === 0) return 'bg-red-500'
  if (strength <= 2) return 'bg-orange-500'
  if (strength === 3) return 'bg-yellow-500'
  if (strength === 4) return 'bg-blue-500'
  return 'bg-green-500'
})

const passwordStrengthTextColor = computed(() => {
  const strength = passwordStrength.value
  if (strength === 0) return 'text-red-500'
  if (strength <= 2) return 'text-orange-500'
  if (strength === 3) return 'text-yellow-500'
  if (strength === 4) return 'text-blue-500'
  return 'text-green-500'
})

// Email validation
const isValidEmail = computed(() => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return emailRegex.test(form.email)
})

// Username validation
const isValidUsername = computed(() => {
  return form.username.length >= 3 && /^[a-zA-Z0-9_-]+$/.test(form.username)
})

// Form validation
const isFormValid = computed(() => {
  return (
    form.email &&
    isValidEmail.value &&
    form.username &&
    isValidUsername.value &&
    form.password &&
    form.password === confirmPassword.value &&
    form.password.length >= 8 &&
    acceptTerms.value
  )
})

const validateForm = (): boolean => {
  let isValid = true
  errors.email = ''
  errors.username = ''
  errors.password = ''
  errors.confirmPassword = ''

  // Validate email
  if (!form.email) {
    errors.email = 'Email is required'
    isValid = false
  } else if (!isValidEmail.value) {
    errors.email = 'Please enter a valid email address'
    isValid = false
  }

  // Validate username
  if (!form.username) {
    errors.username = 'Username is required'
    isValid = false
  } else if (form.username.length < 3) {
    errors.username = 'Username must be at least 3 characters'
    isValid = false
  } else if (!isValidUsername.value) {
    errors.username = 'Username can only contain letters, numbers, hyphens and underscores'
    isValid = false
  }

  // Validate password
  if (!form.password) {
    errors.password = 'Password is required'
    isValid = false
  } else if (form.password.length < 8) {
    errors.password = 'Password must be at least 8 characters'
    isValid = false
  }

  // Validate confirm password
  if (!confirmPassword.value) {
    errors.confirmPassword = 'Please confirm your password'
    isValid = false
  } else if (form.password !== confirmPassword.value) {
    errors.confirmPassword = 'Passwords do not match'
    isValid = false
  }

  return isValid
}

const handleRegister = async () => {
  error.value = null

  if (!validateForm()) {
    return
  }

  if (!acceptTerms.value) {
    error.value = 'You must accept the Terms & Conditions to continue'
    return
  }

  const result = await register(form)

  if (!result.success) {
    error.value = result.error || 'Registration failed. Please try again.'
  }
}

// Clear error when user starts typing
watch(() => form.email, () => { errors.email = '' })
watch(() => form.username, () => { errors.username = '' })
watch(() => form.password, () => { errors.password = '' })
watch(() => confirmPassword.value, () => { errors.confirmPassword = '' })
</script>
