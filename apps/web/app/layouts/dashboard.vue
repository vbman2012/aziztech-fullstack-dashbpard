<script setup lang="ts">
const { user, logout } = useAuth()
const route = useRoute()
const { t } = useI18n()

const isSidebarOpen = ref(false)

const navigation = computed(() => [
  {
    label: t('nav.dashboard'),
    icon: 'i-lucide-layout-dashboard',
    to: '/dashboard'
  },
  {
    label: t('nav.users'),
    icon: 'i-lucide-users',
    to: '/dashboard/users'
  },
  {
    label: t('nav.roles'),
    icon: 'i-lucide-shield',
    to: '/dashboard/roles'
  },
  {
    label: t('nav.settings'),
    icon: 'i-lucide-settings',
    to: '/dashboard/settings'
  }
])

const userMenuItems = computed(() => [
  [{
    label: user.value?.email || '',
    slot: 'account',
    disabled: true
  }],
  [{
    label: t('nav.profile'),
    icon: 'i-lucide-user',
    click: () => navigateTo('/dashboard/profile')
  }, {
    label: t('nav.settings'),
    icon: 'i-lucide-settings',
    click: () => navigateTo('/dashboard/settings')
  }],
  [{
    label: t('auth.logout'),
    icon: 'i-lucide-log-out',
    click: logout
  }]
])

const isActiveRoute = (path: string) => {
  if (path === '/dashboard') {
    return route.path === path
  }
  return route.path.startsWith(path)
}

// Close sidebar on route change (mobile)
watch(() => route.path, () => {
  isSidebarOpen.value = false
})
</script>

<template>
  <div class="min-h-screen bg-gray-50 dark:bg-gray-900">
    <!-- Header -->
    <header class="sticky top-0 z-50 border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-950">
      <div class="flex items-center justify-between px-4 py-3">
        <div class="flex items-center gap-4">
          <UButton
            icon="i-lucide-menu"
            variant="ghost"
            color="neutral"
            class="lg:hidden"
            @click="isSidebarOpen = !isSidebarOpen"
          />
          <NuxtLink to="/dashboard" class="flex items-center gap-2">
            <AppLogo class="h-8" />
          </NuxtLink>
        </div>

        <div class="flex items-center gap-2">
          <LanguageSwitcher />

          <UColorModeButton />

          <UButton
            icon="i-lucide-bell"
            variant="ghost"
            color="neutral"
          />

          <UDropdownMenu :items="userMenuItems">
            <UButton
              variant="ghost"
              color="neutral"
              trailing-icon="i-lucide-chevron-down"
            >
              <div class="flex items-center gap-2">
                <UAvatar
                  :alt="user?.full_name || user?.username"
                  size="xs"
                />
                <span class="hidden sm:inline">{{ user?.username }}</span>
              </div>
            </UButton>
          </UDropdownMenu>
        </div>
      </div>
    </header>

    <div class="flex">
      <!-- Sidebar -->
      <aside
        class="fixed inset-y-0 start-0 z-40 w-64 border-e border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-950 pt-16 transition-transform duration-200 lg:translate-x-0 rtl:lg:-translate-x-0"
        :class="isSidebarOpen ? 'translate-x-0 rtl:-translate-x-0' : '-translate-x-full rtl:translate-x-full'"
      >
        <nav class="h-full overflow-y-auto px-3 py-4">
          <ul class="space-y-1">
            <li v-for="item in navigation" :key="item.to">
              <UButton
                :to="item.to"
                variant="ghost"
                color="neutral"
                block
                :active="isActiveRoute(item.to)"
                class="justify-start"
              >
                <UIcon :name="item.icon" class="w-5 h-5" />
                <span>{{ item.label }}</span>
              </UButton>
            </li>
          </ul>
        </nav>
      </aside>

      <!-- Overlay for mobile -->
      <div
        v-if="isSidebarOpen"
        class="fixed inset-0 z-30 bg-gray-900/50 lg:hidden"
        @click="isSidebarOpen = false"
      />

      <!-- Main content -->
      <main class="flex-1 lg:ms-64">
        <div class="container mx-auto px-4 py-6">
          <slot />
        </div>
      </main>
    </div>
  </div>
</template>
