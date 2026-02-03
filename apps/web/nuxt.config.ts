// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  modules: ['@nuxt/eslint', '@nuxt/ui', '@nuxtjs/i18n'],

  devtools: {
    enabled: true
  },

  css: ['~/assets/css/main.css'],

  runtimeConfig: {
    public: {
      apiBase: 'http://localhost:8000/api/v1'
    }
  },

  routeRules: {
    '/': { prerender: true }
  },

  // Sourcemap configuration
  sourcemap: {
    server: false,
    client: true
  },

  compatibilityDate: '2025-01-15',

  vite: {
    build: {
      sourcemap: false
    }
  },

  // Type safety and validation
  typescript: {
    strict: true,
    typeCheck: false, // Disabled due to vite-plugin-checker bug - use IDE for type checking
    shim: false
  },

  eslint: {
    config: {
      stylistic: {
        commaDangle: 'never',
        braceStyle: '1tbs'
      }
    }
  },

  i18n: {
    locales: [
      {
        code: 'en',
        name: 'English',
        iso: 'en-US',
        file: 'en.json',
        dir: 'ltr'
      },
      {
        code: 'ar',
        name: 'العربية',
        iso: 'ar-SA',
        file: 'ar.json',
        dir: 'rtl'
      }
    ],
    langDir: 'locales',
    defaultLocale: 'en',
    strategy: 'no_prefix',
    detectBrowserLanguage: {
      useCookie: true,
      cookieKey: 'i18n_redirected',
      redirectOn: 'root',
      alwaysRedirect: false,
      fallbackLocale: 'en'
    },
    vueI18n: './i18n.config.ts',
    compilation: {
      strictMessage: false,
      escapeHtml: true
    },
    customRoutes: 'config',
    pages: {},
    skipSettingLocaleOnNavigate: false,
    types: 'composition',
    debug: false,
    // Production optimizations
    bundle: {
      compositionOnly: true,
      runtimeOnly: false,
      fullInstall: true,
      dropMessageCompiler: false
    }
  }
})
