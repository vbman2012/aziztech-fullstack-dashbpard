<script setup lang="ts">
definePageMeta({
  middleware: 'auth',
  layout: 'dashboard'
})

useSeoMeta({
  title: 'Roles & Permissions'
})
</script>

<template>
  <div>
    <div class="mb-6">
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
        Roles & Permissions
      </h1>
      <p class="mt-2 text-gray-600 dark:text-gray-400">
        Manage roles and their permissions
      </p>
    </div>

    <UAlert
      color="primary"
      variant="soft"
      title="Coming Soon"
      description="Role management interface is under development. You can manage roles via the API endpoints."
    />
  </div>
</template>
