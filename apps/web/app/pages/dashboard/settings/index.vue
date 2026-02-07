<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import {
  useI18n,
  useApi,
  useAuth,
  useToast,
  useSeoMeta,
  definePageMeta,
  useColorMode,
  useRuntimeConfig
} from '#imports'
import { logger } from '~/utils/logger'
import type {
  UserUpdateMe,
  UserProfile,
  UserProfileUpdate,
  UserAttachment,
  TOTPSetupResponse,
  TOTPStatusResponse
} from '~/types/api'

definePageMeta({
  middleware: 'auth',
  layout: 'dashboard'
})

const { t } = useI18n()
const config = useRuntimeConfig()

useSeoMeta({
  title: () => t('settings.title'),
  description: () => t('settings.description')
})

const { apiFetch } = useApi()
const { user, fetchUser } = useAuth()
const toast = useToast()
const colorMode = useColorMode()

// Copy text to clipboard
const copyToClipboard = async (text: string) => {
  await navigator.clipboard.writeText(text)
  toast.add({ title: t('common.copied'), color: 'success' })
}

// Base URL for static files (avatar, attachments) - remove /api/v1 prefix
const staticBaseUrl = computed(() => {
  const base = config.public.apiBase || 'http://localhost:8000'
  // Remove /api/v1 or similar API prefix to get the root URL
  return base.replace(/\/api\/v\d+$/, '')
})

// Active tab
const activeTab = ref('profile')

// Tab items
const tabs = computed(() => [
  {
    value: 'profile',
    label: t('settings.tabs.profile'),
    icon: 'i-lucide-user'
  },
  {
    value: 'social',
    label: t('settings.tabs.social'),
    icon: 'i-lucide-share-2'
  },
  {
    value: 'files',
    label: t('settings.tabs.files'),
    icon: 'i-lucide-paperclip'
  },
  {
    value: 'appearance',
    label: t('settings.tabs.appearance'),
    icon: 'i-lucide-palette'
  },
  {
    value: 'notifications',
    label: t('settings.tabs.notifications'),
    icon: 'i-lucide-bell'
  },
  {
    value: 'security',
    label: t('settings.tabs.security'),
    icon: 'i-lucide-shield'
  }
])

// ============================================================================
// Profile Data
// ============================================================================
const profile = ref<UserProfile | null>(null)
const attachments = ref<UserAttachment[]>([])
const isLoadingProfile = ref(true)

// Profile form state
const profileForm = ref({
  // Basic info (from user)
  email: '',
  username: '',
  full_name: '',
  // Extended profile
  bio: '',
  phone: '',
  address: '',
  city: '',
  country: '',
  postal_code: '',
  job_title: '',
  company: '',
  website: ''
})

// Social links form
const socialForm = ref({
  facebook_url: '',
  linkedin_url: '',
  twitter_url: '',
  github_url: '',
  instagram_url: ''
})

const isProfileSubmitting = ref(false)
const isSocialSubmitting = ref(false)

// Fetch profile data
const fetchProfile = async () => {
  isLoadingProfile.value = true
  try {
    const data = await apiFetch<UserProfile>('/profile/me')
    profile.value = data
    attachments.value = data.attachments || []

    // Update form with profile data
    socialForm.value = {
      facebook_url: data.facebook_url || '',
      linkedin_url: data.linkedin_url || '',
      twitter_url: data.twitter_url || '',
      github_url: data.github_url || '',
      instagram_url: data.instagram_url || ''
    }

    profileForm.value = {
      ...profileForm.value,
      bio: data.bio || '',
      phone: data.phone || '',
      address: data.address || '',
      city: data.city || '',
      country: data.country || '',
      postal_code: data.postal_code || '',
      job_title: data.job_title || '',
      company: data.company || '',
      website: data.website || ''
    }
  } catch (error) {
    logger.error('Failed to fetch profile', error as Error)
  } finally {
    isLoadingProfile.value = false
  }
}

// Watch for user changes
watch(
  user,
  (newUser) => {
    if (newUser) {
      profileForm.value = {
        ...profileForm.value,
        email: newUser.email || '',
        username: newUser.username || '',
        full_name: newUser.full_name || ''
      }
    }
  },
  { immediate: true }
)

onMounted(() => {
  fetchProfile()
})

// ============================================================================
// Avatar Upload
// ============================================================================
const avatarInput = ref<HTMLInputElement | null>(null)
const isUploadingAvatar = ref(false)

const avatarUrl = computed(() => {
  if (profile.value?.avatar_url) {
    return `${staticBaseUrl.value}${profile.value.avatar_url}`
  }
  return null
})

const userInitials = computed(() => {
  const name = user.value?.full_name || user.value?.username || 'U'
  return name
    .split(' ')
    .map((n) => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)
})

const triggerAvatarUpload = () => {
  avatarInput.value?.click()
}

const handleAvatarUpload = async (event: Event) => {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (!file) {
    return
  }

  // Validate file type
  if (!file.type.startsWith('image/')) {
    toast.add({
      title: t('settings.avatar.invalidType'),
      color: 'error'
    })
    return
  }

  // Validate file size (5MB)
  if (file.size > 5 * 1024 * 1024) {
    toast.add({
      title: t('settings.avatar.tooLarge'),
      color: 'error'
    })
    return
  }

  isUploadingAvatar.value = true
  try {
    const formData = new FormData()
    formData.append('file', file)

    const response = await apiFetch<{ avatar_url: string }>('/profile/me/avatar', {
      method: 'POST',
      body: formData
    })

    if (profile.value) {
      profile.value.avatar_url = response.avatar_url
    }

    toast.add({
      title: t('settings.avatar.uploadSuccess'),
      color: 'success'
    })
  } catch (error) {
    logger.error('Failed to upload avatar', error as Error)
    toast.add({
      title: t('settings.avatar.uploadFailed'),
      color: 'error'
    })
  } finally {
    isUploadingAvatar.value = false
    target.value = ''
  }
}

const deleteAvatar = async () => {
  try {
    await apiFetch('/profile/me/avatar', { method: 'DELETE' })

    if (profile.value) {
      profile.value.avatar_url = null
    }

    toast.add({
      title: t('settings.avatar.deleteSuccess'),
      color: 'success'
    })
  } catch (error) {
    logger.error('Failed to delete avatar', error as Error)
    toast.add({
      title: t('errors.generic'),
      color: 'error'
    })
  }
}

// ============================================================================
// Profile Update
// ============================================================================
const handleProfileUpdate = async () => {
  isProfileSubmitting.value = true
  try {
    // Update basic user info
    const userPayload: UserUpdateMe = {}
    if (profileForm.value.email !== user.value?.email) {
      userPayload.email = profileForm.value.email
    }
    if (profileForm.value.full_name !== user.value?.full_name) {
      userPayload.full_name = profileForm.value.full_name || undefined
    }

    if (Object.keys(userPayload).length > 0) {
      await apiFetch('/users/me', { method: 'PATCH', body: userPayload })
      await fetchUser()
    }

    // Update extended profile
    const profilePayload: UserProfileUpdate = {
      bio: profileForm.value.bio || undefined,
      phone: profileForm.value.phone || undefined,
      address: profileForm.value.address || undefined,
      city: profileForm.value.city || undefined,
      country: profileForm.value.country || undefined,
      postal_code: profileForm.value.postal_code || undefined,
      job_title: profileForm.value.job_title || undefined,
      company: profileForm.value.company || undefined,
      website: profileForm.value.website || undefined
    }

    await apiFetch('/profile/me', { method: 'PATCH', body: profilePayload })

    toast.add({
      title: t('settings.profileUpdateSuccess'),
      color: 'success'
    })
  } catch (error) {
    logger.error('Failed to update profile', error as Error)
    toast.add({
      title: t('errors.generic'),
      color: 'error'
    })
  } finally {
    isProfileSubmitting.value = false
  }
}

// ============================================================================
// Social Links Update
// ============================================================================
const handleSocialUpdate = async () => {
  isSocialSubmitting.value = true
  try {
    const payload: UserProfileUpdate = {
      facebook_url: socialForm.value.facebook_url || undefined,
      linkedin_url: socialForm.value.linkedin_url || undefined,
      twitter_url: socialForm.value.twitter_url || undefined,
      github_url: socialForm.value.github_url || undefined,
      instagram_url: socialForm.value.instagram_url || undefined
    }

    await apiFetch('/profile/me', { method: 'PATCH', body: payload })

    toast.add({
      title: t('settings.socialUpdateSuccess'),
      color: 'success'
    })
  } catch (error) {
    logger.error('Failed to update social links', error as Error)
    toast.add({
      title: t('errors.generic'),
      color: 'error'
    })
  } finally {
    isSocialSubmitting.value = false
  }
}

// ============================================================================
// File Attachments
// ============================================================================
const fileInput = ref<HTMLInputElement | null>(null)
const isUploadingFile = ref(false)
const uploadCategory = ref('document')
const uploadDescription = ref('')

const categoryOptions = computed(() => [
  { label: t('settings.files.categories.resume'), value: 'resume' },
  { label: t('settings.files.categories.certificate'), value: 'certificate' },
  { label: t('settings.files.categories.document'), value: 'document' },
  { label: t('settings.files.categories.image'), value: 'image' },
  { label: t('settings.files.categories.other'), value: 'other' }
])

const triggerFileUpload = () => {
  fileInput.value?.click()
}

const handleFileUpload = async (event: Event) => {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (!file) {
    return
  }

  // Validate file size (10MB)
  if (file.size > 10 * 1024 * 1024) {
    toast.add({
      title: t('settings.files.tooLarge'),
      color: 'error'
    })
    return
  }

  isUploadingFile.value = true
  try {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('category', uploadCategory.value)
    if (uploadDescription.value) {
      formData.append('description', uploadDescription.value)
    }

    const response = await apiFetch<{ attachment: UserAttachment }>('/profile/me/attachments', {
      method: 'POST',
      body: formData
    })

    attachments.value.push(response.attachment)
    uploadDescription.value = ''

    toast.add({
      title: t('settings.files.uploadSuccess'),
      color: 'success'
    })
  } catch (error) {
    logger.error('Failed to upload file', error as Error)
    toast.add({
      title: t('settings.files.uploadFailed'),
      color: 'error'
    })
  } finally {
    isUploadingFile.value = false
    target.value = ''
  }
}

const deleteAttachment = async (attachment: UserAttachment) => {
  try {
    await apiFetch(`/profile/me/attachments/${attachment.id}`, { method: 'DELETE' })
    attachments.value = attachments.value.filter((a) => a.id !== attachment.id)

    toast.add({
      title: t('settings.files.deleteSuccess'),
      color: 'success'
    })
  } catch (error) {
    logger.error('Failed to delete attachment', error as Error)
    toast.add({
      title: t('errors.generic'),
      color: 'error'
    })
  }
}

const downloadAttachment = (attachment: UserAttachment) => {
  window.open(
    `${staticBaseUrl.value}/api/v1/profile/me/attachments/${attachment.id}/download`,
    '_blank'
  )
}

const formatFileSize = (bytes: number) => {
  if (bytes < 1024) {
    return `${bytes} B`
  }
  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`
  }
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

const getFileIcon = (fileType: string) => {
  if (fileType.startsWith('image/')) {
    return 'i-lucide-image'
  }
  if (fileType.includes('pdf')) {
    return 'i-lucide-file-text'
  }
  if (fileType.includes('word') || fileType.includes('document')) {
    return 'i-lucide-file-text'
  }
  if (fileType.includes('excel') || fileType.includes('spreadsheet')) {
    return 'i-lucide-file-spreadsheet'
  }
  return 'i-lucide-file'
}

// ============================================================================
// Appearance Settings
// ============================================================================
const themeOptions = computed(() => [
  { label: t('settings.theme.light'), value: 'light', icon: 'i-lucide-sun' },
  { label: t('settings.theme.dark'), value: 'dark', icon: 'i-lucide-moon' },
  { label: t('settings.theme.system'), value: 'system', icon: 'i-lucide-monitor' }
])

const selectedTheme = ref(colorMode.preference || 'system')

watch(selectedTheme, (newTheme) => {
  colorMode.preference = newTheme
  localStorage.setItem('theme-preference', newTheme)
  toast.add({
    title: t('settings.themeChanged'),
    color: 'success'
  })
})

onMounted(() => {
  const savedTheme = localStorage.getItem('theme-preference')
  if (savedTheme) {
    selectedTheme.value = savedTheme
  }
})

// ============================================================================
// Notification Settings
// ============================================================================
const notificationSettings = ref({
  emailNotifications: true,
  pushNotifications: false,
  marketingEmails: false,
  securityAlerts: true,
  weeklyDigest: true,
  newFeatures: true
})

const isNotificationsSubmitting = ref(false)

onMounted(() => {
  const saved = localStorage.getItem('notification-settings')
  if (saved) {
    try {
      notificationSettings.value = { ...notificationSettings.value, ...JSON.parse(saved) }
    } catch (e) {
      logger.error('Failed to parse notification settings', e as Error)
    }
  }
})

const handleNotificationUpdate = () => {
  isNotificationsSubmitting.value = true
  try {
    localStorage.setItem('notification-settings', JSON.stringify(notificationSettings.value))

    toast.add({
      title: t('settings.notificationsUpdateSuccess'),
      color: 'success'
    })
  } catch (error) {
    logger.error('Failed to update notification settings', error as Error)
    toast.add({
      title: t('errors.generic'),
      color: 'error'
    })
  } finally {
    isNotificationsSubmitting.value = false
  }
}

// ============================================================================
// Security Settings
// ============================================================================
const passwordForm = ref({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const isPasswordSubmitting = ref(false)

const passwordsMatch = computed(() => {
  return passwordForm.value.newPassword === passwordForm.value.confirmPassword
})

const isPasswordValid = computed(() => {
  return (
    passwordForm.value.currentPassword.length >= 1 &&
    passwordForm.value.newPassword.length >= 8 &&
    passwordsMatch.value
  )
})

const handlePasswordChange = async () => {
  if (!isPasswordValid.value) {
    return
  }

  isPasswordSubmitting.value = true
  try {
    await apiFetch('/auth/change-password', {
      method: 'POST',
      body: {
        current_password: passwordForm.value.currentPassword,
        new_password: passwordForm.value.newPassword
      }
    })

    toast.add({
      title: t('settings.passwordChangeSuccess'),
      color: 'success'
    })

    passwordForm.value = { currentPassword: '', newPassword: '', confirmPassword: '' }
  } catch (error) {
    logger.error('Failed to change password', error as Error)
    toast.add({
      title: t('settings.passwordChangeFailed'),
      color: 'error'
    })
  } finally {
    isPasswordSubmitting.value = false
  }
}

// ============================================================================
// Two-Factor Authentication (2FA)
// ============================================================================
const twoFactorEnabled = ref(false)
const twoFactorSetup = ref<TOTPSetupResponse | null>(null)
const isSettingUp2FA = ref(false)
const isEnabling2FA = ref(false)
const isDisabling2FA = ref(false)
const show2FASetupModal = ref(false)
const show2FADisableModal = ref(false)
const totpVerifyCode = ref('')
const disableForm = ref({
  password: '',
  code: ''
})

// Fetch 2FA status
const fetch2FAStatus = async () => {
  try {
    const status = await apiFetch<TOTPStatusResponse>('/auth/2fa/status')
    twoFactorEnabled.value = status.enabled
  } catch (error) {
    logger.error('Failed to fetch 2FA status', error as Error)
  }
}

// Start 2FA setup
const start2FASetup = async () => {
  isSettingUp2FA.value = true
  try {
    const setup = await apiFetch<TOTPSetupResponse>('/auth/2fa/setup', {
      method: 'POST'
    })
    twoFactorSetup.value = setup
    show2FASetupModal.value = true
  } catch (error) {
    logger.error('Failed to setup 2FA', error as Error)
    toast.add({
      title: t('settings.twoFactor.setupFailed'),
      color: 'error'
    })
  } finally {
    isSettingUp2FA.value = false
  }
}

// Enable 2FA with verification code
const enable2FA = async () => {
  if (totpVerifyCode.value.length !== 6) {
    return
  }

  isEnabling2FA.value = true
  try {
    await apiFetch('/auth/2fa/enable', {
      method: 'POST',
      body: { code: totpVerifyCode.value }
    })

    twoFactorEnabled.value = true
    show2FASetupModal.value = false
    twoFactorSetup.value = null
    totpVerifyCode.value = ''

    toast.add({
      title: t('settings.twoFactor.enableSuccess'),
      color: 'success'
    })
  } catch (error) {
    logger.error('Failed to enable 2FA', error as Error)
    toast.add({
      title: t('settings.twoFactor.invalidCode'),
      color: 'error'
    })
  } finally {
    isEnabling2FA.value = false
  }
}

// Disable 2FA
const disable2FA = async () => {
  if (disableForm.value.code.length !== 6 || !disableForm.value.password) {
    return
  }

  isDisabling2FA.value = true
  try {
    await apiFetch('/auth/2fa/disable', {
      method: 'POST',
      body: disableForm.value
    })

    twoFactorEnabled.value = false
    show2FADisableModal.value = false
    disableForm.value = { password: '', code: '' }

    toast.add({
      title: t('settings.twoFactor.disableSuccess'),
      color: 'success'
    })
  } catch (error) {
    logger.error('Failed to disable 2FA', error as Error)
    toast.add({
      title: t('settings.twoFactor.disableFailed'),
      color: 'error'
    })
  } finally {
    isDisabling2FA.value = false
  }
}

// Cancel 2FA setup
const cancel2FASetup = () => {
  show2FASetupModal.value = false
  twoFactorSetup.value = null
  totpVerifyCode.value = ''
}

// Fetch 2FA status on mount
onMounted(() => {
  fetch2FAStatus()
})
</script>

<template>
  <div class="max-w-6xl mx-auto">
    <!-- Page Header with Avatar -->
    <div class="mb-8">
      <div
        class="relative bg-gradient-to-r from-primary-500 to-primary-700 dark:from-primary-700 dark:to-primary-900 rounded-2xl p-8 overflow-hidden"
      >
        <!-- Background Pattern -->
        <div class="absolute inset-0 opacity-10">
          <svg class="w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
            <pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse">
              <circle cx="1" cy="1" r="1" fill="white" />
            </pattern>
            <rect width="100%" height="100%" fill="url(#grid)" />
          </svg>
        </div>

        <div class="relative flex flex-col sm:flex-row items-center gap-6">
          <!-- Avatar -->
          <div class="relative group">
            <div
              class="w-28 h-28 rounded-full bg-white dark:bg-gray-800 border-4 border-white dark:border-gray-700 shadow-xl flex items-center justify-center overflow-hidden"
            >
              <img
                v-if="avatarUrl"
                :src="avatarUrl"
                :alt="user?.full_name || user?.username"
                class="w-full h-full object-cover"
              />
              <span v-else class="text-3xl font-bold text-primary-600 dark:text-primary-400">
                {{ userInitials }}
              </span>
            </div>

            <!-- Upload overlay -->
            <div
              class="absolute inset-0 rounded-full bg-black/50 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center cursor-pointer"
              @click="triggerAvatarUpload"
            >
              <UIcon v-if="!isUploadingAvatar" name="i-lucide-camera" class="w-8 h-8 text-white" />
              <UIcon v-else name="i-lucide-loader-2" class="w-8 h-8 text-white animate-spin" />
            </div>

            <!-- Delete button -->
            <button
              v-if="avatarUrl"
              class="absolute -bottom-1 -right-1 p-1.5 bg-error-500 text-white rounded-full shadow-lg hover:bg-error-600 transition-colors"
              @click.stop="deleteAvatar"
            >
              <UIcon name="i-lucide-x" class="w-4 h-4" />
            </button>
          </div>

          <input
            ref="avatarInput"
            type="file"
            accept="image/*"
            class="hidden"
            @change="handleAvatarUpload"
          />

          <!-- User Info -->
          <div class="text-center sm:text-start">
            <h1 class="text-2xl font-bold text-white">
              {{ user?.full_name || user?.username }}
            </h1>
            <p class="text-primary-100">
              {{ user?.email }}
            </p>
            <div class="flex items-center gap-2 mt-2">
              <UBadge v-if="user?.is_superuser" color="warning" variant="solid">
                {{ t('users.admin') }}
              </UBadge>
              <UBadge v-if="profile?.job_title" color="neutral" variant="soft">
                {{ profile.job_title }}
              </UBadge>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Settings Tabs -->
    <div class="grid grid-cols-1 lg:grid-cols-4 gap-6">
      <!-- Sidebar Navigation -->
      <div class="lg:col-span-1">
        <UCard class="sticky top-4">
          <nav class="space-y-1">
            <button
              v-for="tab in tabs"
              :key="tab.value"
              class="w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-all"
              :class="[
                activeTab === tab.value
                  ? 'bg-primary-50 dark:bg-primary-900/20 text-primary-600 dark:text-primary-400 font-medium'
                  : 'text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800'
              ]"
              @click="activeTab = tab.value"
            >
              <UIcon :name="tab.icon" class="w-5 h-5" />
              <span>{{ tab.label }}</span>
            </button>
          </nav>
        </UCard>
      </div>

      <!-- Main Content -->
      <div class="lg:col-span-3 space-y-6">
        <!-- Profile Tab -->
        <template v-if="activeTab === 'profile'">
          <UCard>
            <template #header>
              <div class="flex items-center gap-3">
                <div class="p-2 bg-primary-100 dark:bg-primary-900/30 rounded-lg">
                  <UIcon name="i-lucide-user" class="w-5 h-5 text-primary" />
                </div>
                <div>
                  <h3 class="text-lg font-semibold">
                    {{ t('settings.profile.title') }}
                  </h3>
                  <p class="text-sm text-gray-500">
                    {{ t('settings.profile.description') }}
                  </p>
                </div>
              </div>
            </template>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
              <!-- Basic Info Section -->
              <div class="md:col-span-2">
                <h4
                  class="text-sm font-medium text-gray-900 dark:text-white mb-4 flex items-center gap-2"
                >
                  <UIcon name="i-lucide-info" class="w-4 h-4" />
                  {{ t('settings.profile.basicInfo') }}
                </h4>
              </div>

              <UFormField :label="t('settings.profile.fullName')">
                <UInput
                  v-model="profileForm.full_name"
                  :placeholder="t('settings.profile.fullNamePlaceholder')"
                  icon="i-lucide-user"
                />
              </UFormField>

              <UFormField :label="t('settings.profile.email')">
                <UInput
                  v-model="profileForm.email"
                  type="email"
                  :placeholder="t('settings.profile.emailPlaceholder')"
                  icon="i-lucide-mail"
                />
              </UFormField>

              <UFormField :label="t('settings.profile.phone')">
                <UInput
                  v-model="profileForm.phone"
                  :placeholder="t('settings.profile.phonePlaceholder')"
                  icon="i-lucide-phone"
                />
              </UFormField>

              <UFormField :label="t('settings.profile.website')">
                <UInput
                  v-model="profileForm.website"
                  :placeholder="t('settings.profile.websitePlaceholder')"
                  icon="i-lucide-globe"
                />
              </UFormField>

              <div class="md:col-span-2">
                <UFormField :label="t('settings.profile.bio')">
                  <UTextarea
                    v-model="profileForm.bio"
                    :placeholder="t('settings.profile.bioPlaceholder')"
                    :rows="3"
                  />
                </UFormField>
              </div>

              <!-- Professional Section -->
              <div class="md:col-span-2 pt-4 border-t border-gray-200 dark:border-gray-700">
                <h4
                  class="text-sm font-medium text-gray-900 dark:text-white mb-4 flex items-center gap-2"
                >
                  <UIcon name="i-lucide-briefcase" class="w-4 h-4" />
                  {{ t('settings.profile.professional') }}
                </h4>
              </div>

              <UFormField :label="t('settings.profile.jobTitle')">
                <UInput
                  v-model="profileForm.job_title"
                  :placeholder="t('settings.profile.jobTitlePlaceholder')"
                  icon="i-lucide-briefcase"
                />
              </UFormField>

              <UFormField :label="t('settings.profile.company')">
                <UInput
                  v-model="profileForm.company"
                  :placeholder="t('settings.profile.companyPlaceholder')"
                  icon="i-lucide-building"
                />
              </UFormField>

              <!-- Address Section -->
              <div class="md:col-span-2 pt-4 border-t border-gray-200 dark:border-gray-700">
                <h4
                  class="text-sm font-medium text-gray-900 dark:text-white mb-4 flex items-center gap-2"
                >
                  <UIcon name="i-lucide-map-pin" class="w-4 h-4" />
                  {{ t('settings.profile.addressSection') }}
                </h4>
              </div>

              <div class="md:col-span-2">
                <UFormField :label="t('settings.profile.address')">
                  <UInput
                    v-model="profileForm.address"
                    :placeholder="t('settings.profile.addressPlaceholder')"
                    icon="i-lucide-home"
                  />
                </UFormField>
              </div>

              <UFormField :label="t('settings.profile.city')">
                <UInput
                  v-model="profileForm.city"
                  :placeholder="t('settings.profile.cityPlaceholder')"
                />
              </UFormField>

              <UFormField :label="t('settings.profile.country')">
                <UInput
                  v-model="profileForm.country"
                  :placeholder="t('settings.profile.countryPlaceholder')"
                />
              </UFormField>

              <UFormField :label="t('settings.profile.postalCode')">
                <UInput
                  v-model="profileForm.postal_code"
                  :placeholder="t('settings.profile.postalCodePlaceholder')"
                />
              </UFormField>
            </div>

            <template #footer>
              <div class="flex justify-end">
                <UButton
                  color="primary"
                  :loading="isProfileSubmitting"
                  @click="handleProfileUpdate"
                >
                  {{ t('common.save') }}
                </UButton>
              </div>
            </template>
          </UCard>
        </template>

        <!-- Social Links Tab -->
        <template v-if="activeTab === 'social'">
          <UCard>
            <template #header>
              <div class="flex items-center gap-3">
                <div class="p-2 bg-blue-100 dark:bg-blue-900/30 rounded-lg">
                  <UIcon name="i-lucide-share-2" class="w-5 h-5 text-blue-600 dark:text-blue-400" />
                </div>
                <div>
                  <h3 class="text-lg font-semibold">
                    {{ t('settings.social.title') }}
                  </h3>
                  <p class="text-sm text-gray-500">
                    {{ t('settings.social.description') }}
                  </p>
                </div>
              </div>
            </template>

            <div class="space-y-4">
              <UFormField label="LinkedIn">
                <UInput
                  v-model="socialForm.linkedin_url"
                  placeholder="https://linkedin.com/in/username"
                  icon="i-simple-icons-linkedin"
                />
              </UFormField>

              <UFormField label="GitHub">
                <UInput
                  v-model="socialForm.github_url"
                  placeholder="https://github.com/username"
                  icon="i-simple-icons-github"
                />
              </UFormField>

              <UFormField label="X (Twitter)">
                <UInput
                  v-model="socialForm.twitter_url"
                  placeholder="https://x.com/username"
                  icon="i-simple-icons-x"
                />
              </UFormField>

              <UFormField label="Facebook">
                <UInput
                  v-model="socialForm.facebook_url"
                  placeholder="https://facebook.com/username"
                  icon="i-simple-icons-facebook"
                />
              </UFormField>

              <UFormField label="Instagram">
                <UInput
                  v-model="socialForm.instagram_url"
                  placeholder="https://instagram.com/username"
                  icon="i-simple-icons-instagram"
                />
              </UFormField>
            </div>

            <template #footer>
              <div class="flex justify-end">
                <UButton color="primary" :loading="isSocialSubmitting" @click="handleSocialUpdate">
                  {{ t('common.save') }}
                </UButton>
              </div>
            </template>
          </UCard>
        </template>

        <!-- Files Tab -->
        <template v-if="activeTab === 'files'">
          <UCard>
            <template #header>
              <div class="flex items-center justify-between">
                <div class="flex items-center gap-3">
                  <div class="p-2 bg-green-100 dark:bg-green-900/30 rounded-lg">
                    <UIcon
                      name="i-lucide-paperclip"
                      class="w-5 h-5 text-green-600 dark:text-green-400"
                    />
                  </div>
                  <div>
                    <h3 class="text-lg font-semibold">
                      {{ t('settings.files.title') }}
                    </h3>
                    <p class="text-sm text-gray-500">
                      {{ t('settings.files.description') }}
                    </p>
                  </div>
                </div>
                <UButton
                  icon="i-lucide-upload"
                  :loading="isUploadingFile"
                  @click="triggerFileUpload"
                >
                  {{ t('settings.files.upload') }}
                </UButton>
              </div>
            </template>

            <input
              ref="fileInput"
              type="file"
              class="hidden"
              accept=".pdf,.doc,.docx,.xls,.xlsx,.txt,.csv,.jpg,.jpeg,.png,.gif,.webp"
              @change="handleFileUpload"
            />

            <!-- Upload Options -->
            <div v-if="isUploadingFile" class="mb-6 p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <UFormField :label="t('settings.files.category')">
                  <USelect v-model="uploadCategory" :items="categoryOptions" value-key="value" />
                </UFormField>
                <UFormField :label="t('settings.files.descriptionLabel')">
                  <UInput
                    v-model="uploadDescription"
                    :placeholder="t('settings.files.descriptionPlaceholder')"
                  />
                </UFormField>
              </div>
            </div>

            <!-- Files List -->
            <div v-if="attachments.length > 0" class="space-y-3">
              <div
                v-for="attachment in attachments"
                :key="attachment.id"
                class="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
              >
                <div class="flex items-center gap-4">
                  <div class="p-2 bg-white dark:bg-gray-900 rounded-lg shadow-sm">
                    <UIcon
                      :name="getFileIcon(attachment.file_type)"
                      class="w-6 h-6 text-gray-500"
                    />
                  </div>
                  <div>
                    <p class="font-medium text-gray-900 dark:text-white">
                      {{ attachment.filename }}
                    </p>
                    <div class="flex items-center gap-2 text-sm text-gray-500">
                      <UBadge color="neutral" variant="soft" size="xs">
                        {{ attachment.category }}
                      </UBadge>
                      <span>{{ formatFileSize(attachment.file_size) }}</span>
                      <span>•</span>
                      <span>{{ new Date(attachment.uploaded_at).toLocaleDateString() }}</span>
                    </div>
                  </div>
                </div>
                <div class="flex items-center gap-2">
                  <UButton
                    variant="ghost"
                    color="neutral"
                    icon="i-lucide-download"
                    size="sm"
                    @click="downloadAttachment(attachment)"
                  />
                  <UButton
                    variant="ghost"
                    color="error"
                    icon="i-lucide-trash-2"
                    size="sm"
                    @click="deleteAttachment(attachment)"
                  />
                </div>
              </div>
            </div>

            <!-- Empty State -->
            <div v-else class="text-center py-12">
              <UIcon
                name="i-lucide-folder-open"
                class="w-12 h-12 text-gray-300 dark:text-gray-600 mx-auto mb-4"
              />
              <p class="text-gray-500 dark:text-gray-400 mb-4">
                {{ t('settings.files.noFiles') }}
              </p>
              <UButton variant="soft" icon="i-lucide-upload" @click="triggerFileUpload">
                {{ t('settings.files.uploadFirst') }}
              </UButton>
            </div>
          </UCard>
        </template>

        <!-- Appearance Tab -->
        <template v-if="activeTab === 'appearance'">
          <UCard>
            <template #header>
              <div class="flex items-center gap-3">
                <div class="p-2 bg-purple-100 dark:bg-purple-900/30 rounded-lg">
                  <UIcon
                    name="i-lucide-palette"
                    class="w-5 h-5 text-purple-600 dark:text-purple-400"
                  />
                </div>
                <div>
                  <h3 class="text-lg font-semibold">
                    {{ t('settings.appearance.title') }}
                  </h3>
                  <p class="text-sm text-gray-500">
                    {{ t('settings.appearance.description') }}
                  </p>
                </div>
              </div>
            </template>

            <div>
              <h4 class="text-sm font-medium text-gray-900 dark:text-white mb-4">
                {{ t('settings.appearance.theme') }}
              </h4>
              <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div
                  v-for="option in themeOptions"
                  :key="option.value"
                  class="relative flex flex-col items-center gap-3 p-6 border-2 rounded-xl cursor-pointer transition-all"
                  :class="[
                    selectedTheme === option.value
                      ? 'border-primary bg-primary-50 dark:bg-primary-900/20'
                      : 'border-gray-200 dark:border-gray-700 hover:border-gray-300 dark:hover:border-gray-600'
                  ]"
                  @click="selectedTheme = option.value"
                >
                  <div
                    class="p-4 rounded-xl"
                    :class="[
                      selectedTheme === option.value
                        ? 'bg-primary-100 dark:bg-primary-900/40'
                        : 'bg-gray-100 dark:bg-gray-800'
                    ]"
                  >
                    <UIcon
                      :name="option.icon"
                      class="w-8 h-8"
                      :class="[selectedTheme === option.value ? 'text-primary' : 'text-gray-500']"
                    />
                  </div>
                  <span
                    class="font-medium"
                    :class="[
                      selectedTheme === option.value
                        ? 'text-primary'
                        : 'text-gray-700 dark:text-gray-300'
                    ]"
                  >
                    {{ option.label }}
                  </span>
                  <UIcon
                    v-if="selectedTheme === option.value"
                    name="i-lucide-check-circle"
                    class="w-5 h-5 text-primary absolute top-2 end-2"
                  />
                </div>
              </div>
            </div>
          </UCard>
        </template>

        <!-- Notifications Tab -->
        <template v-if="activeTab === 'notifications'">
          <UCard>
            <template #header>
              <div class="flex items-center gap-3">
                <div class="p-2 bg-amber-100 dark:bg-amber-900/30 rounded-lg">
                  <UIcon name="i-lucide-bell" class="w-5 h-5 text-amber-600 dark:text-amber-400" />
                </div>
                <div>
                  <h3 class="text-lg font-semibold">
                    {{ t('settings.notifications.title') }}
                  </h3>
                  <p class="text-sm text-gray-500">
                    {{ t('settings.notifications.description') }}
                  </p>
                </div>
              </div>
            </template>

            <div class="space-y-6">
              <div class="space-y-3">
                <h4 class="text-sm font-medium text-gray-900 dark:text-white">
                  {{ t('settings.notifications.email') }}
                </h4>

                <div class="space-y-3">
                  <div
                    class="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800 rounded-lg"
                  >
                    <div>
                      <p class="font-medium text-gray-900 dark:text-white">
                        {{ t('settings.notifications.emailNotifications') }}
                      </p>
                      <p class="text-sm text-gray-500">
                        {{ t('settings.notifications.emailNotificationsDesc') }}
                      </p>
                    </div>
                    <USwitch v-model="notificationSettings.emailNotifications" />
                  </div>

                  <div
                    class="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800 rounded-lg"
                  >
                    <div>
                      <p class="font-medium text-gray-900 dark:text-white">
                        {{ t('settings.notifications.securityAlerts') }}
                      </p>
                      <p class="text-sm text-gray-500">
                        {{ t('settings.notifications.securityAlertsDesc') }}
                      </p>
                    </div>
                    <USwitch v-model="notificationSettings.securityAlerts" />
                  </div>

                  <div
                    class="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800 rounded-lg"
                  >
                    <div>
                      <p class="font-medium text-gray-900 dark:text-white">
                        {{ t('settings.notifications.weeklyDigest') }}
                      </p>
                      <p class="text-sm text-gray-500">
                        {{ t('settings.notifications.weeklyDigestDesc') }}
                      </p>
                    </div>
                    <USwitch v-model="notificationSettings.weeklyDigest" />
                  </div>

                  <div
                    class="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800 rounded-lg"
                  >
                    <div>
                      <p class="font-medium text-gray-900 dark:text-white">
                        {{ t('settings.notifications.marketingEmails') }}
                      </p>
                      <p class="text-sm text-gray-500">
                        {{ t('settings.notifications.marketingEmailsDesc') }}
                      </p>
                    </div>
                    <USwitch v-model="notificationSettings.marketingEmails" />
                  </div>
                </div>
              </div>
            </div>

            <template #footer>
              <div class="flex justify-end">
                <UButton
                  color="primary"
                  :loading="isNotificationsSubmitting"
                  @click="handleNotificationUpdate"
                >
                  {{ t('common.save') }}
                </UButton>
              </div>
            </template>
          </UCard>
        </template>

        <!-- Security Tab -->
        <template v-if="activeTab === 'security'">
          <div class="space-y-6">
            <UCard>
              <template #header>
                <div class="flex items-center gap-3">
                  <div class="p-2 bg-error-100 dark:bg-error-900/30 rounded-lg">
                    <UIcon name="i-lucide-key" class="w-5 h-5 text-error" />
                  </div>
                  <div>
                    <h3 class="text-lg font-semibold">
                      {{ t('settings.security.changePassword') }}
                    </h3>
                    <p class="text-sm text-gray-500">
                      {{ t('settings.security.changePasswordDesc') }}
                    </p>
                  </div>
                </div>
              </template>

              <div class="space-y-4 max-w-xl">
                <UFormField :label="t('settings.security.currentPassword')">
                  <UInput
                    v-model="passwordForm.currentPassword"
                    type="password"
                    :placeholder="t('settings.security.currentPasswordPlaceholder')"
                    icon="i-lucide-lock"
                  />
                </UFormField>

                <UFormField :label="t('settings.security.newPassword')">
                  <UInput
                    v-model="passwordForm.newPassword"
                    type="password"
                    :placeholder="t('settings.security.newPasswordPlaceholder')"
                    icon="i-lucide-lock"
                  />
                  <template #help>
                    <span class="text-xs text-gray-500">
                      {{ t('settings.security.passwordRequirements') }}
                    </span>
                  </template>
                </UFormField>

                <UFormField :label="t('settings.security.confirmPassword')">
                  <UInput
                    v-model="passwordForm.confirmPassword"
                    type="password"
                    :placeholder="t('settings.security.confirmPasswordPlaceholder')"
                    icon="i-lucide-lock"
                    :color="passwordForm.confirmPassword && !passwordsMatch ? 'error' : undefined"
                  />
                  <template v-if="passwordForm.confirmPassword && !passwordsMatch" #error>
                    {{ t('settings.security.passwordsDoNotMatch') }}
                  </template>
                </UFormField>
              </div>

              <template #footer>
                <div class="flex justify-end">
                  <UButton
                    color="primary"
                    :loading="isPasswordSubmitting"
                    :disabled="!isPasswordValid"
                    @click="handlePasswordChange"
                  >
                    {{ t('settings.security.updatePassword') }}
                  </UButton>
                </div>
              </template>
            </UCard>

            <!-- Two-Factor Authentication -->
            <UCard>
              <template #header>
                <div class="flex items-center gap-3">
                  <div class="p-2 bg-primary-100 dark:bg-primary-900/30 rounded-lg">
                    <UIcon name="i-lucide-smartphone" class="w-5 h-5 text-primary" />
                  </div>
                  <div class="flex-1">
                    <div class="flex items-center gap-3">
                      <h3 class="text-lg font-semibold">
                        {{ t('settings.twoFactor.title') }}
                      </h3>
                      <UBadge v-if="twoFactorEnabled" color="success" variant="soft">
                        {{ t('settings.twoFactor.enabled') }}
                      </UBadge>
                      <UBadge v-else color="warning" variant="soft">
                        {{ t('settings.twoFactor.disabled') }}
                      </UBadge>
                    </div>
                    <p class="text-sm text-gray-500">
                      {{ t('settings.twoFactor.description') }}
                    </p>
                  </div>
                </div>
              </template>

              <div class="space-y-4">
                <!-- 2FA Status Info -->
                <div
                  class="flex items-start gap-4 p-4 rounded-lg"
                  :class="
                    twoFactorEnabled
                      ? 'bg-success-50 dark:bg-success-900/20 border border-success-200 dark:border-success-800'
                      : 'bg-warning-50 dark:bg-warning-900/20 border border-warning-200 dark:border-warning-800'
                  "
                >
                  <div
                    class="p-2 rounded-full"
                    :class="
                      twoFactorEnabled
                        ? 'bg-success-100 dark:bg-success-900/30'
                        : 'bg-warning-100 dark:bg-warning-900/30'
                    "
                  >
                    <UIcon
                      :name="twoFactorEnabled ? 'i-lucide-shield-check' : 'i-lucide-shield-alert'"
                      class="w-6 h-6"
                      :class="twoFactorEnabled ? 'text-success' : 'text-warning'"
                    />
                  </div>
                  <div class="flex-1">
                    <h4
                      class="font-medium"
                      :class="
                        twoFactorEnabled
                          ? 'text-success-700 dark:text-success-300'
                          : 'text-warning-700 dark:text-warning-300'
                      "
                    >
                      {{
                        twoFactorEnabled
                          ? t('settings.twoFactor.statusEnabled')
                          : t('settings.twoFactor.statusDisabled')
                      }}
                    </h4>
                    <p
                      class="text-sm mt-1"
                      :class="
                        twoFactorEnabled
                          ? 'text-success-600 dark:text-success-400'
                          : 'text-warning-600 dark:text-warning-400'
                      "
                    >
                      {{
                        twoFactorEnabled
                          ? t('settings.twoFactor.statusEnabledDesc')
                          : t('settings.twoFactor.statusDisabledDesc')
                      }}
                    </p>
                  </div>
                </div>

                <!-- Supported Apps Info -->
                <div class="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
                  <h4 class="font-medium text-gray-900 dark:text-white mb-2">
                    {{ t('settings.twoFactor.supportedApps') }}
                  </h4>
                  <div class="flex flex-wrap gap-3">
                    <div
                      class="flex items-center gap-2 px-3 py-1.5 bg-white dark:bg-gray-700 rounded-full border border-gray-200 dark:border-gray-600"
                    >
                      <UIcon name="i-simple-icons-google" class="w-4 h-4" />
                      <span class="text-sm">Google Authenticator</span>
                    </div>
                    <div
                      class="flex items-center gap-2 px-3 py-1.5 bg-white dark:bg-gray-700 rounded-full border border-gray-200 dark:border-gray-600"
                    >
                      <UIcon name="i-simple-icons-microsoft" class="w-4 h-4" />
                      <span class="text-sm">Microsoft Authenticator</span>
                    </div>
                    <div
                      class="flex items-center gap-2 px-3 py-1.5 bg-white dark:bg-gray-700 rounded-full border border-gray-200 dark:border-gray-600"
                    >
                      <UIcon name="i-simple-icons-1password" class="w-4 h-4" />
                      <span class="text-sm">1Password</span>
                    </div>
                    <div
                      class="flex items-center gap-2 px-3 py-1.5 bg-white dark:bg-gray-700 rounded-full border border-gray-200 dark:border-gray-600"
                    >
                      <UIcon name="i-lucide-shield" class="w-4 h-4" />
                      <span class="text-sm">Authy</span>
                    </div>
                  </div>
                </div>
              </div>

              <template #footer>
                <div class="flex justify-end gap-3">
                  <UButton
                    v-if="!twoFactorEnabled"
                    color="primary"
                    :loading="isSettingUp2FA"
                    @click="start2FASetup"
                  >
                    <UIcon name="i-lucide-shield-plus" class="w-4 h-4 me-2" />
                    {{ t('settings.twoFactor.enable') }}
                  </UButton>
                  <UButton v-else color="error" variant="soft" @click="show2FADisableModal = true">
                    <UIcon name="i-lucide-shield-off" class="w-4 h-4 me-2" />
                    {{ t('settings.twoFactor.disable') }}
                  </UButton>
                </div>
              </template>
            </UCard>

            <!-- Account Info -->
            <UCard>
              <template #header>
                <div class="flex items-center gap-3">
                  <div class="p-2 bg-info-100 dark:bg-info-900/30 rounded-lg">
                    <UIcon name="i-lucide-info" class="w-5 h-5 text-info" />
                  </div>
                  <div>
                    <h3 class="text-lg font-semibold">
                      {{ t('settings.security.accountInfo') }}
                    </h3>
                    <p class="text-sm text-gray-500">
                      {{ t('settings.security.accountInfoDesc') }}
                    </p>
                  </div>
                </div>
              </template>

              <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div class="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
                  <p class="text-sm text-gray-500 mb-1">
                    {{ t('settings.security.accountCreated') }}
                  </p>
                  <p class="font-medium text-gray-900 dark:text-white">
                    {{ user?.created_at ? new Date(user.created_at).toLocaleDateString() : '—' }}
                  </p>
                </div>
                <div class="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
                  <p class="text-sm text-gray-500 mb-1">
                    {{ t('settings.security.lastUpdated') }}
                  </p>
                  <p class="font-medium text-gray-900 dark:text-white">
                    {{ user?.updated_at ? new Date(user.updated_at).toLocaleDateString() : '—' }}
                  </p>
                </div>
                <div class="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
                  <p class="text-sm text-gray-500 mb-1">
                    {{ t('settings.security.accountStatus') }}
                  </p>
                  <UBadge :color="user?.is_active ? 'success' : 'error'" variant="soft">
                    {{ user?.is_active ? t('users.active') : t('users.inactive') }}
                  </UBadge>
                </div>
              </div>
            </UCard>
          </div>
        </template>
      </div>
    </div>

    <!-- 2FA Setup Modal -->
    <UModal v-model:open="show2FASetupModal" :title="t('settings.twoFactor.setupTitle')">
      <template #content>
        <div class="p-6 space-y-6">
          <!-- Step 1: Scan QR Code -->
          <div class="text-center">
            <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
              {{ t('settings.twoFactor.step1Title') }}
            </h3>
            <p class="text-sm text-gray-500 mb-4">
              {{ t('settings.twoFactor.step1Desc') }}
            </p>

            <!-- QR Code -->
            <div v-if="twoFactorSetup?.qr_code" class="flex justify-center mb-4">
              <div class="p-4 bg-white rounded-xl shadow-lg">
                <img
                  :src="`data:image/png;base64,${twoFactorSetup.qr_code}`"
                  alt="2FA QR Code"
                  class="w-48 h-48"
                />
              </div>
            </div>

            <!-- Manual Entry -->
            <div class="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <p class="text-xs text-gray-500 mb-2">
                {{ t('settings.twoFactor.manualEntry') }}
              </p>
              <div class="flex items-center justify-center gap-2">
                <code
                  class="px-3 py-1.5 bg-gray-100 dark:bg-gray-700 rounded font-mono text-sm select-all"
                >
                  {{ twoFactorSetup?.secret }}
                </code>
                <UButton
                  variant="ghost"
                  color="neutral"
                  size="xs"
                  icon="i-lucide-copy"
                  @click="copyToClipboard(twoFactorSetup?.secret || '')"
                />
              </div>
            </div>
          </div>

          <!-- Step 2: Verify Code -->
          <div>
            <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
              {{ t('settings.twoFactor.step2Title') }}
            </h3>
            <p class="text-sm text-gray-500 mb-4">
              {{ t('settings.twoFactor.step2Desc') }}
            </p>

            <div class="max-w-xs mx-auto">
              <UInput
                v-model="totpVerifyCode"
                size="lg"
                class="text-center font-mono text-2xl tracking-widest"
                placeholder="000000"
                maxlength="6"
                :disabled="isEnabling2FA"
                @keyup.enter="enable2FA"
              />
            </div>
          </div>
        </div>
      </template>

      <template #footer>
        <div class="flex justify-end gap-3">
          <UButton variant="ghost" color="neutral" @click="cancel2FASetup">
            {{ t('common.cancel') }}
          </UButton>
          <UButton
            color="primary"
            :loading="isEnabling2FA"
            :disabled="totpVerifyCode.length !== 6"
            @click="enable2FA"
          >
            {{ t('settings.twoFactor.verify') }}
          </UButton>
        </div>
      </template>
    </UModal>

    <!-- 2FA Disable Modal -->
    <UModal v-model:open="show2FADisableModal" :title="t('settings.twoFactor.disableTitle')">
      <template #content>
        <div class="p-6 space-y-4">
          <div
            class="flex items-start gap-4 p-4 bg-warning-50 dark:bg-warning-900/20 border border-warning-200 dark:border-warning-800 rounded-lg"
          >
            <UIcon
              name="i-lucide-alert-triangle"
              class="w-6 h-6 text-warning flex-shrink-0 mt-0.5"
            />
            <div>
              <h4 class="font-medium text-warning-700 dark:text-warning-300">
                {{ t('settings.twoFactor.disableWarningTitle') }}
              </h4>
              <p class="text-sm mt-1 text-warning-600 dark:text-warning-400">
                {{ t('settings.twoFactor.disableWarningDesc') }}
              </p>
            </div>
          </div>

          <UFormField :label="t('settings.twoFactor.passwordLabel')">
            <UInput
              v-model="disableForm.password"
              type="password"
              :placeholder="t('settings.twoFactor.passwordPlaceholder')"
              icon="i-lucide-lock"
            />
          </UFormField>

          <UFormField :label="t('settings.twoFactor.codeLabel')">
            <UInput
              v-model="disableForm.code"
              class="font-mono"
              placeholder="000000"
              maxlength="6"
            />
          </UFormField>
        </div>
      </template>

      <template #footer>
        <div class="flex justify-end gap-3">
          <UButton variant="ghost" color="neutral" @click="show2FADisableModal = false">
            {{ t('common.cancel') }}
          </UButton>
          <UButton
            color="error"
            :loading="isDisabling2FA"
            :disabled="disableForm.code.length !== 6 || !disableForm.password"
            @click="disable2FA"
          >
            {{ t('settings.twoFactor.confirmDisable') }}
          </UButton>
        </div>
      </template>
    </UModal>
  </div>
</template>
