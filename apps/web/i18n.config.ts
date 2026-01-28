// @ts-expect-error - defineI18nConfig is auto-imported by Nuxt i18n
export default defineI18nConfig(() => ({
  legacy: false,
  locale: 'en',
  fallbackLocale: 'en',
  messages: {},

  // Number formats
  numberFormats: {
    en: {
      currency: {
        style: 'currency',
        currency: 'USD',
        notation: 'standard'
      },
      decimal: {
        style: 'decimal',
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
      },
      percent: {
        style: 'percent',
        useGrouping: false
      }
    },
    ar: {
      currency: {
        style: 'currency',
        currency: 'SAR',
        notation: 'standard'
      },
      decimal: {
        style: 'decimal',
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
      },
      percent: {
        style: 'percent',
        useGrouping: false
      }
    }
  },

  // Date time formats
  datetimeFormats: {
    en: {
      short: {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      },
      long: {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        weekday: 'long',
        hour: 'numeric',
        minute: 'numeric'
      },
      time: {
        hour: 'numeric',
        minute: 'numeric',
        second: 'numeric'
      }
    },
    ar: {
      short: {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      },
      long: {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        weekday: 'long',
        hour: 'numeric',
        minute: 'numeric'
      },
      time: {
        hour: 'numeric',
        minute: 'numeric',
        second: 'numeric'
      }
    }
  },

  // Pluralization rules
  pluralRules: {
    ar: (choice: number) => {
      if (choice === 0) {
        return 0
      }
      if (choice === 1) {
        return 1
      }
      if (choice === 2) {
        return 2
      }
      if (choice >= 3 && choice <= 10) {
        return 3
      }
      if (choice >= 11 && choice <= 99) {
        return 4
      }
      return 5
    }
  }
}))
