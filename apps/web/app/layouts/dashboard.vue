<script setup lang="ts">
const { user, logout } = useAuth()
const route = useRoute()
const { t } = useI18n()

const isSidebarOpen = ref(false)
const isSidebarCollapsed = ref(false)

// Track expanded groups - initialize with default values to avoid hydration mismatch
const expandedGroups = ref<Record<string, boolean>>({
  main: true,
  management: true,
  content: true,
  system: true
})

// Persist sidebar state in localStorage
onMounted(() => {
  // Only access localStorage after mount to avoid hydration mismatch
  if (typeof window !== 'undefined') {
    const savedState = localStorage.getItem('sidebarCollapsed')
    if (savedState !== null) {
      isSidebarCollapsed.value = savedState === 'true'
    }

    const savedExpandedGroups = localStorage.getItem('expandedGroups')
    if (savedExpandedGroups) {
      try {
        expandedGroups.value = JSON.parse(savedExpandedGroups)
      } catch (e) {
        // Keep default values if parsing fails
        console.error('Failed to parse expandedGroups from localStorage', e)
      }
    }
  }
})

watch(isSidebarCollapsed, (newVal) => {
  if (typeof window !== 'undefined') {
    localStorage.setItem('sidebarCollapsed', String(newVal))
  }
})

watch(
  expandedGroups,
  (newVal) => {
    if (typeof window !== 'undefined') {
      localStorage.setItem('expandedGroups', JSON.stringify(newVal))
    }
  },
  { deep: true }
)

const toggleGroup = (groupKey: string) => {
  expandedGroups.value[groupKey] = !expandedGroups.value[groupKey]
}

const navigationGroups = computed(() => [
  {
    key: 'main',
    label: t('nav.main'),
    color: 'primary' as const,
    textColor: 'text-blue-600 dark:text-blue-400',
    bgColor: 'bg-blue-50 dark:bg-blue-900/20',
    borderColor: 'border-blue-200 dark:border-blue-800',
    size: 'text-xs',
    fontFamily: 'font-bold',
    items: [
      {
        label: t('nav.dashboard'),
        icon: 'i-lucide-layout-dashboard',
        to: '/dashboard',
        badge: null
      },
      {
        label: t('nav.analytics'),
        icon: 'i-lucide-bar-chart-3',
        to: '/dashboard/analytics',
        badge: null
      }
    ]
  },
  {
    key: 'management',
    label: t('nav.management'),
    color: 'secondary' as const,
    textColor: 'text-purple-600 dark:text-purple-400',
    bgColor: 'bg-purple-50 dark:bg-purple-900/20',
    borderColor: 'border-purple-200 dark:border-purple-800',
    size: 'text-[11px]',
    fontFamily: 'font-semibold',
    items: [
      {
        label: t('nav.users'),
        icon: 'i-lucide-users',
        to: '/dashboard/users',
        badge: null
      },
      {
        label: t('nav.roles'),
        icon: 'i-lucide-shield',
        to: '/dashboard/roles',
        badge: null
      },
      {
        label: t('nav.permissions'),
        icon: 'i-lucide-lock',
        to: '/dashboard/permissions',
        badge: null
      }
    ]
  },
  {
    key: 'content',
    label: t('nav.content'),
    color: 'success' as const,
    textColor: 'text-emerald-600 dark:text-emerald-400',
    bgColor: 'bg-emerald-50 dark:bg-emerald-900/20',
    borderColor: 'border-emerald-200 dark:border-emerald-800',
    size: 'text-[11px]',
    fontFamily: 'font-semibold',
    items: [
      {
        label: t('nav.documents'),
        icon: 'i-lucide-file-text',
        to: '/dashboard/documents',
        badge: 'New'
      },
      {
        label: t('nav.media'),
        icon: 'i-lucide-image',
        to: '/dashboard/media',
        badge: null
      }
    ]
  },
  {
    key: 'system',
    label: t('nav.system'),
    color: 'warning' as const,
    textColor: 'text-orange-600 dark:text-orange-400',
    bgColor: 'bg-orange-50 dark:bg-orange-900/20',
    borderColor: 'border-orange-200 dark:border-orange-800',
    size: 'text-xs',
    fontFamily: 'font-bold',
    items: [
      {
        label: t('nav.settings'),
        icon: 'i-lucide-settings',
        to: '/dashboard/settings',
        badge: null
      },
      {
        label: t('nav.logs'),
        icon: 'i-lucide-file-search',
        to: '/dashboard/logs',
        badge: null
      }
    ]
  }
])

const userMenuItems = computed(() => [
  [
    {
      label: user.value?.email || '',
      slot: 'account',
      disabled: true
    }
  ],
  [
    {
      label: t('nav.profile'),
      icon: 'i-lucide-user',
      onSelect: () => navigateTo('/dashboard/profile')
    },
    {
      label: t('nav.settings'),
      icon: 'i-lucide-settings',
      onSelect: () => navigateTo('/dashboard/settings')
    }
  ],
  [
    {
      label: t('auth.logout'),
      icon: 'i-lucide-log-out',
      onSelect: () => logout()
    }
  ]
])

const isActiveRoute = (path: string) => {
  // Exact match for dashboard home
  if (path === '/dashboard' && route.path === '/dashboard') {
    return true
  }

  // For other routes, check if current path starts with the menu item path
  if (path !== '/dashboard' && route.path.startsWith(path)) {
    return true
  }

  return false
}

const toggleSidebar = () => {
  isSidebarCollapsed.value = !isSidebarCollapsed.value
}

// Close sidebar on route change (mobile)
watch(
  () => route.path,
  () => {
    isSidebarOpen.value = false
  }
)
</script>

<template>
  <div class="min-h-screen bg-gray-50 dark:bg-gray-900">
    <!-- Header -->
    <header
      class="sticky top-0 z-30 border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-950"
      :class="isSidebarCollapsed ? 'lg:ms-20' : 'lg:ms-64'"
    >
      <div class="flex items-center justify-between px-4 py-3 transition-all duration-300">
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

          <UButton icon="i-lucide-bell" variant="ghost" color="neutral" />

          <UDropdownMenu :items="userMenuItems">
            <UButton variant="ghost" color="neutral" trailing-icon="i-lucide-chevron-down">
              <div class="flex items-center gap-2">
                <UAvatar :alt="user?.full_name || user?.username" size="xs" />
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
        class="fixed inset-y-0 start-0 z-50 border-e border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-950 transition-all duration-300 lg:translate-x-0 rtl:lg:-translate-x-0 flex flex-col"
        :class="[
          isSidebarOpen
            ? 'translate-x-0 rtl:-translate-x-0'
            : '-translate-x-full rtl:translate-x-full',
          isSidebarCollapsed ? 'w-20' : 'w-64'
        ]"
      >
        <!-- Sidebar Header -->
        <div
          class="flex items-center justify-between px-4 py-3 border-b border-gray-200 dark:border-gray-800"
        >
          <div v-if="!isSidebarCollapsed" class="flex items-center gap-2">
            <UIcon name="i-lucide-layers" class="w-5 h-5 text-primary-500" />
            <span class="font-semibold text-sm text-gray-900 dark:text-white">{{
              t('common.menu')
            }}</span>
          </div>
          <UButton
            :icon="isSidebarCollapsed ? 'i-lucide-panel-left-open' : 'i-lucide-panel-left-close'"
            variant="ghost"
            color="neutral"
            size="sm"
            class="hidden lg:flex"
            @click="toggleSidebar"
          />
        </div>

        <!-- Sidebar Navigation -->
        <nav class="flex-1 overflow-y-auto px-3 py-4 space-y-4 min-h-0">
          <div v-for="group in navigationGroups" :key="group.key" class="space-y-1">
            <!-- Group Header (Clickable when not collapsed) -->
            <div
              v-if="!isSidebarCollapsed"
              :class="[
                'flex items-center justify-between px-3 py-2.5 rounded-lg cursor-pointer transition-all duration-200',
                group.bgColor,
                'hover:shadow-sm'
              ]"
              @click="toggleGroup(group.key)"
            >
              <div class="flex items-center gap-2">
                <span
                  :class="[
                    group.size,
                    group.fontFamily,
                    group.textColor,
                    'uppercase tracking-wider'
                  ]"
                >
                  {{ group.label }}
                </span>
                <UBadge
                  v-if="group.items.length"
                  :label="String(group.items.length)"
                  size="xs"
                  :color="group.color"
                  variant="subtle"
                />
              </div>
              <UIcon
                :name="
                  expandedGroups[group.key] ? 'i-lucide-chevron-down' : 'i-lucide-chevron-right'
                "
                :class="['w-4 h-4 transition-transform duration-200', group.textColor]"
              />
            </div>

            <!-- Divider when collapsed -->
            <div v-else :class="['border-t my-2', group.borderColor]" />

            <!-- Group Items (Collapsible) -->
            <Transition
              enter-active-class="transition-all duration-200 ease-out"
              enter-from-class="opacity-0 -translate-y-2 max-h-0"
              enter-to-class="opacity-100 translate-y-0 max-h-screen"
              leave-active-class="transition-all duration-150 ease-in"
              leave-from-class="opacity-100 translate-y-0 max-h-screen"
              leave-to-class="opacity-0 -translate-y-2 max-h-0"
            >
              <ul
                v-show="isSidebarCollapsed || expandedGroups[group.key]"
                class="space-y-1 overflow-hidden"
                :class="isSidebarCollapsed ? '' : 'mt-1'"
              >
                <li v-for="item in group.items" :key="item.to">
                  <UTooltip
                    :text="item.label"
                    :disabled="!isSidebarCollapsed"
                    :popper="{ placement: 'right' }"
                  >
                    <UButton
                      :to="item.to"
                      variant="ghost"
                      :color="isActiveRoute(item.to) ? 'primary' : 'neutral'"
                      block
                      :class="[
                        'transition-all duration-200',
                        isSidebarCollapsed ? 'justify-center px-0' : 'justify-start ms-2',
                        isActiveRoute(item.to)
                          ? 'bg-primary-50 dark:bg-primary-900/20 text-primary-600 dark:text-primary-400 font-semibold'
                          : ''
                      ]"
                    >
                      <UIcon :name="item.icon" class="w-5 h-5 flex-shrink-0" />
                      <span v-if="!isSidebarCollapsed" class="truncate">{{ item.label }}</span>
                      <UBadge
                        v-if="item.badge && !isSidebarCollapsed"
                        :label="item.badge"
                        size="xs"
                        color="primary"
                        class="ms-auto"
                      />
                      <div
                        v-else-if="item.badge && isSidebarCollapsed"
                        class="absolute top-1 end-1 w-2 h-2 bg-primary-500 rounded-full"
                      />
                    </UButton>
                  </UTooltip>
                </li>
              </ul>
            </Transition>
          </div>
        </nav>

        <!-- Sidebar Footer -->
        <div class="border-t border-gray-200 dark:border-gray-800 p-3 space-y-2 flex-shrink-0">
          <UTooltip
            :text="t('nav.help')"
            :disabled="!isSidebarCollapsed"
            :popper="{ placement: 'right' }"
          >
            <UButton
              icon="i-lucide-help-circle"
              variant="ghost"
              color="neutral"
              block
              :class="isSidebarCollapsed ? 'justify-center px-0' : 'justify-start'"
            >
              <span v-if="!isSidebarCollapsed">{{ t('nav.help') }}</span>
            </UButton>
          </UTooltip>

          <UTooltip
            :text="t('nav.documentation')"
            :disabled="!isSidebarCollapsed"
            :popper="{ placement: 'right' }"
          >
            <UButton
              icon="i-lucide-book-open"
              variant="ghost"
              color="neutral"
              block
              :class="isSidebarCollapsed ? 'justify-center px-0' : 'justify-start'"
            >
              <span v-if="!isSidebarCollapsed">{{ t('nav.documentation') }}</span>
            </UButton>
          </UTooltip>

          <!-- User Info (Footer) -->
          <div v-if="!isSidebarCollapsed" class="mt-4 p-3 rounded-lg bg-gray-50 dark:bg-gray-900">
            <div class="flex items-center gap-3">
              <UAvatar :alt="user?.full_name || user?.username" size="sm" />
              <div class="flex-1 min-w-0">
                <p class="text-sm font-medium text-gray-900 dark:text-white truncate">
                  {{ user?.full_name || user?.username }}
                </p>
                <p class="text-xs text-gray-500 dark:text-gray-400 truncate">
                  {{ user?.email }}
                </p>
              </div>
            </div>
          </div>
          <div v-else class="flex justify-center">
            <UAvatar :alt="user?.full_name || user?.username" size="sm" />
          </div>
        </div>
      </aside>

      <!-- Overlay for mobile -->
      <div
        v-if="isSidebarOpen"
        class="fixed inset-0 z-30 bg-gray-900/50 lg:hidden"
        @click="isSidebarOpen = false"
      />

      <!-- Main content -->
      <main
        class="flex-1 transition-all duration-300 pt-2"
        :class="isSidebarCollapsed ? 'lg:ms-20' : 'lg:ms-64'"
      >
        <div class="container mx-auto px-2 py-3">
          <!-- Breadcrumb -->
          <div class="mb-6">
            <Breadcrumb />
          </div>

          <slot />
        </div>
      </main>
    </div>
  </div>
</template>
