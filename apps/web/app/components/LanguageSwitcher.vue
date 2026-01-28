<script setup lang="ts">
import { computed, watch, onMounted } from 'vue'
import { useI18n } from '#imports'

const { locale, setLocale } = useI18n()

type SupportedLocale = 'en' | 'ar'

interface LocaleItem {
  code: SupportedLocale
  name: string
  icon: string
  dir: 'ltr' | 'rtl'
}

const availableLocales: LocaleItem[] = [
  {
    code: 'en',
    name: 'English',
    icon: 'i-lucide-globe',
    dir: 'ltr'
  },
  {
    code: 'ar',
    name: 'العربية',
    icon: 'i-lucide-languages',
    dir: 'rtl'
  }
]

const currentLocale = computed((): LocaleItem => {
  const current = availableLocales.find((l) => l.code === locale.value)
  return current ?? availableLocales[0]!
})

const switchLanguage = async (newLocale: SupportedLocale) => {
  if (newLocale === locale.value) {
    return
  }

  const selectedLocale = availableLocales.find((l) => l.code === newLocale)
  if (!selectedLocale) {
    return
  }

  try {
    // Update document direction immediately
    updateDirection(selectedLocale.dir, newLocale)

    // Set locale
    await setLocale(newLocale)
  } catch (error) {
    console.error('Failed to switch language:', error)
  }
}

const updateDirection = (dir: 'ltr' | 'rtl', lang: string) => {
  if (import.meta.client) {
    document.documentElement.dir = dir
    document.documentElement.lang = lang
    document.body.style.direction = dir
  }
}

// Initialize direction on mount
onMounted(() => {
  updateDirection(currentLocale.value.dir, locale.value as string)
})

// Watch for locale changes (from external sources)
watch(
  locale,
  (newLocale) => {
    const selectedLocale = availableLocales.find((l) => l.code === newLocale)
    if (selectedLocale) {
      updateDirection(selectedLocale.dir, newLocale as string)
    }
  },
  { immediate: true }
)
</script>

<template>
  <UPopover>
    <UButton
      color="neutral"
      variant="ghost"
      :leading-icon="currentLocale.icon"
      trailing-icon="i-lucide-chevron-down"
      :label="currentLocale.name"
      :aria-label="`${$t('common.language')}: ${currentLocale.name}`"
    />

    <template #content>
      <div class="p-1 min-w-[140px]">
        <button
          v-for="lang in availableLocales"
          :key="lang.code"
          type="button"
          class="w-full flex items-center gap-2 px-3 py-2 text-sm rounded-md hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
          :class="{ 'bg-gray-50 dark:bg-gray-800/50': lang.code === locale }"
          @click="switchLanguage(lang.code)"
        >
          <UIcon :name="lang.icon" class="w-4 h-4 flex-shrink-0" />
          <span class="truncate">{{ lang.name }}</span>
          <UIcon
            v-if="lang.code === locale"
            name="i-lucide-check"
            class="w-4 h-4 ms-auto flex-shrink-0 text-primary-500"
          />
        </button>
      </div>
    </template>
  </UPopover>
</template>
