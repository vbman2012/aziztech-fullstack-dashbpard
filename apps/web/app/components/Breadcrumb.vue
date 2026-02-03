<script setup lang="ts">
const route = useRoute()
const { t } = useI18n()

interface BreadcrumbItem {
  label: string
  to?: string
  icon?: string
}

const breadcrumbs = computed<BreadcrumbItem[]>(() => {
  const paths = route.path.split('/').filter(Boolean)
  const items: BreadcrumbItem[] = [
    {
      label: t('nav.dashboard'),
      to: '/dashboard',
      icon: 'i-lucide-home'
    }
  ]

  // If we're on the dashboard home page, return just the home item
  if (paths.length === 1 && paths[0] === 'dashboard') {
    return items
  }

  let currentPath = ''
  for (let i = 0; i < paths.length; i++) {
    const segment = paths[i]

    // Skip if segment is undefined or empty
    if (!segment) {
      continue
    }

    currentPath += `/${segment}`

    // Skip the first 'dashboard' segment as it's already added
    if (segment === 'dashboard') {
      continue
    }

    // Handle dynamic routes (e.g., [id])
    if (segment.match(/^\d+$/)) {
      // This is likely an ID, we'll get the label from route meta or query
      const entityName = route.meta?.breadcrumbName as string
      items.push({
        label: entityName || `#${segment}`,
        to: currentPath
      })
      continue
    }

    // Handle special segments
    let label: string = segment
    let icon: string | undefined

    // Map common segments to their i18n keys
    const segmentMap: Record<string, { label: string, icon?: string }> = {
      users: { label: t('nav.users'), icon: 'i-lucide-users' },
      roles: { label: t('nav.roles'), icon: 'i-lucide-shield' },
      permissions: { label: t('nav.permissions'), icon: 'i-lucide-lock' },
      settings: { label: t('nav.settings'), icon: 'i-lucide-settings' },
      profile: { label: t('nav.profile'), icon: 'i-lucide-user' },
      documents: { label: t('nav.documents'), icon: 'i-lucide-file-text' },
      media: { label: t('nav.media'), icon: 'i-lucide-image' },
      logs: { label: t('nav.logs'), icon: 'i-lucide-activity' },
      analytics: { label: t('nav.analytics'), icon: 'i-lucide-bar-chart-3' },
      create: { label: t('common.create') },
      edit: { label: t('common.edit') }
    }

    if (segmentMap[segment]) {
      const mapped = segmentMap[segment]
      label = mapped.label
      icon = mapped.icon
    } else {
      // Capitalize first letter
      label = segment.charAt(0).toUpperCase() + segment.slice(1)
    }

    // Don't make the last item clickable
    const isLast = i === paths.length - 1
    items.push({
      label,
      to: isLast ? undefined : currentPath,
      icon
    })
  }

  return items
})
</script>

<template>
  <nav aria-label="Breadcrumb" class="flex items-center gap-2 text-sm">
    <template v-for="(item, index) in breadcrumbs" :key="item.to || item.label">
      <!-- Separator -->
      <UIcon
        v-if="index > 0"
        name="i-lucide-chevron-right"
        class="w-4 h-4 text-gray-400 dark:text-gray-600 flex-shrink-0"
      />

      <!-- Breadcrumb Item -->
      <div class="flex items-center gap-1.5">
        <UIcon
          v-if="item.icon"
          :name="item.icon"
          class="w-4 h-4 flex-shrink-0"
          :class="item.to ? 'text-gray-500 dark:text-gray-400' : 'text-gray-900 dark:text-white'"
        />
        <NuxtLink
          v-if="item.to"
          :to="item.to"
          class="text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white transition-colors duration-150 truncate max-w-[200px]"
        >
          {{ item.label }}
        </NuxtLink>
        <span v-else class="font-medium text-gray-900 dark:text-white truncate max-w-[200px]">
          {{ item.label }}
        </span>
      </div>
    </template>
  </nav>
</template>
