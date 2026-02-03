<script setup lang="ts">
import { logger, LogLevel, type LogEntry } from '~/utils/logger'

definePageMeta({
  layout: 'dashboard',
  middleware: ['auth']
})

const logs = ref<LogEntry[]>([])
const selectedLevel = ref<string | null>(null)

const logLevels = [
  { label: 'All Levels', value: null },
  { label: 'Debug', value: LogLevel.DEBUG },
  { label: 'Info', value: LogLevel.INFO },
  { label: 'Warning', value: LogLevel.WARN },
  { label: 'Error', value: LogLevel.ERROR },
  { label: 'Fatal', value: LogLevel.FATAL }
]

const filteredLogs = computed(() => {
  if (!selectedLevel.value) {
    return logs.value
  }
  return logs.value.filter(log => log.level === selectedLevel.value)
})

const errorCount = computed(
  () =>
    logs.value.filter(log => log.level === LogLevel.ERROR || log.level === LogLevel.FATAL).length
)
const warnCount = computed(() => logs.value.filter(log => log.level === LogLevel.WARN).length)
const infoCount = computed(() => logs.value.filter(log => log.level === LogLevel.INFO).length)
const debugCount = computed(() => logs.value.filter(log => log.level === LogLevel.DEBUG).length)

const refreshLogs = () => {
  logs.value = logger.getStoredLogs()
}

const clearAllLogs = () => {
  // Simple clear without confirmation
  logger.clearLogs()
  logs.value = []
}

const exportLogs = () => {
  const jsonLogs = logger.exportLogs()
  const blob = new Blob([jsonLogs], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `logs-${new Date().toISOString()}.json`
  a.click()
  URL.revokeObjectURL(url)
}

const getLevelColor = (level: string) => {
  switch (level) {
    case LogLevel.DEBUG:
      return 'neutral'
    case LogLevel.INFO:
      return 'info'
    case LogLevel.WARN:
      return 'warning'
    case LogLevel.ERROR:
    case LogLevel.FATAL:
      return 'error'
    default:
      return 'neutral'
  }
}

const formatTimestamp = (timestamp: string) => {
  const date = new Date(timestamp)
  return date.toLocaleString()
}

onMounted(() => {
  refreshLogs()
})
</script>

<template>
  <UDashboardPage>
    <UDashboardPanel grow>
      <UDashboardNavbar title="Logs Viewer" />

      <UDashboardPanelContent>
        <div class="space-y-6">
          <!-- Controls -->
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-3">
              <UButton
                icon="i-lucide-refresh-cw"
                color="neutral"
                variant="ghost"
                @click="refreshLogs"
              >
                {{ $t('common.refresh') }}
              </UButton>

              <UButton
                icon="i-lucide-trash-2"
                color="error"
                variant="ghost"
                @click="clearAllLogs"
              >
                {{ $t('common.clear') }}
              </UButton>

              <UButton
                icon="i-lucide-download"
                color="neutral"
                variant="ghost"
                @click="exportLogs"
              >
                {{ $t('common.export') }}
              </UButton>
            </div>

            <USelectMenu
              v-model="selectedLevel"
              :options="logLevels"
              placeholder="Filter by level"
              class="w-40"
            />
          </div>

          <!-- Stats -->
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
            <UCard>
              <div class="text-center">
                <div class="text-2xl font-bold">
                  {{ logs.length }}
                </div>
                <div class="text-sm text-gray-500">
                  Total Logs
                </div>
              </div>
            </UCard>

            <UCard>
              <div class="text-center">
                <div class="text-2xl font-bold text-red-500">
                  {{ errorCount }}
                </div>
                <div class="text-sm text-gray-500">
                  Errors
                </div>
              </div>
            </UCard>

            <UCard>
              <div class="text-center">
                <div class="text-2xl font-bold text-yellow-500">
                  {{ warnCount }}
                </div>
                <div class="text-sm text-gray-500">
                  Warnings
                </div>
              </div>
            </UCard>

            <UCard>
              <div class="text-center">
                <div class="text-2xl font-bold text-blue-500">
                  {{ infoCount }}
                </div>
                <div class="text-sm text-gray-500">
                  Info
                </div>
              </div>
            </UCard>

            <UCard>
              <div class="text-center">
                <div class="text-2xl font-bold text-gray-500">
                  {{ debugCount }}
                </div>
                <div class="text-sm text-gray-500">
                  Debug
                </div>
              </div>
            </UCard>
          </div>

          <!-- Logs Table -->
          <UCard>
            <div class="divide-y divide-gray-200 dark:divide-gray-800">
              <div v-if="filteredLogs.length === 0" class="p-8 text-center text-gray-500">
                No logs found
              </div>

              <div
                v-for="(log, index) in filteredLogs"
                :key="index"
                class="p-4 hover:bg-gray-50 dark:hover:bg-gray-800/50"
              >
                <div class="flex items-start gap-3">
                  <!-- Level Badge -->
                  <UBadge :color="getLevelColor(log.level)" variant="subtle" class="mt-1">
                    {{ log.level.toUpperCase() }}
                  </UBadge>

                  <!-- Log Content -->
                  <div class="flex-1 min-w-0">
                    <div class="flex items-center gap-2 mb-1">
                      <span class="font-medium text-gray-900 dark:text-gray-100">
                        {{ log.message }}
                      </span>
                      <span class="text-xs text-gray-500">
                        {{ formatTimestamp(log.timestamp) }}
                      </span>
                    </div>

                    <!-- Error Details -->
                    <div
                      v-if="log.error"
                      class="mt-2 p-2 bg-red-50 dark:bg-red-900/20 rounded text-sm"
                    >
                      <div class="font-medium text-red-700 dark:text-red-400">
                        {{ log.error.name }}: {{ log.error.message }}
                      </div>
                      <pre
                        v-if="log.error.stack"
                        class="mt-1 text-xs text-red-600 dark:text-red-400 overflow-x-auto"
                      >{{ log.error.stack }}</pre>
                    </div>

                    <!-- Context -->
                    <div v-if="log.context" class="mt-2">
                      <details class="text-sm">
                        <summary
                          class="cursor-pointer text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-100"
                        >
                          View Context
                        </summary>
                        <pre
                          class="mt-2 p-2 bg-gray-100 dark:bg-gray-800 rounded text-xs overflow-x-auto"
                        >{{ JSON.stringify(log.context, null, 2) }}</pre>
                      </details>
                    </div>

                    <!-- Route Info -->
                    <div v-if="log.route" class="mt-1 text-xs text-gray-500">
                      <UIcon name="i-lucide-map-pin" class="w-3 h-3" />
                      {{ log.route.path }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </UCard>
        </div>
      </UDashboardPanelContent>
    </UDashboardPanel>
  </UDashboardPage>
</template>
