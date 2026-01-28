<script setup lang="ts">
definePageMeta({
  middleware: 'auth',
  layout: 'dashboard'
})

useSeoMeta({
  title: 'Settings'
})
</script>

<template>
  <div>
    <div class="mb-6">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
        Settings
      </h1>
      <p class="mt-2 text-gray-600 dark:text-gray-400">
        Configure your application settings
      </p>
    </div>

    <UAlert
      color="primary"
      variant="soft"
      title="Coming Soon"
      description="Settings interface is under development."
    />
  </div>
</template>
