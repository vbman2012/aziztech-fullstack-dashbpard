<script setup lang="ts">
import { ref, computed } from 'vue'
import { useI18n, useApi, useToast, useSeoMeta, definePageMeta } from '#imports'
import { logger } from '~/utils/logger'
import type { PermissionResponse, PermissionCreate, PermissionUpdate } from '~/types/api'
import type { DataTableColumn, DataTableAction, DataTableBulkAction } from '~/types/datatable'

definePageMeta({
  middleware: 'auth',
  layout: 'dashboard'
})

const { t } = useI18n()

useSeoMeta({
  title: () => t('permissions.pageTitle'),
  description: () => t('permissions.subtitle')
})

const { apiFetch, useApiFetch } = useApi()
const toast = useToast()

// State
const selectedPermissions = ref<PermissionResponse[]>([])
const isCreateModalOpen = ref(false)
const isEditModalOpen = ref(false)
const isViewModalOpen = ref(false)
const isDeleteModalOpen = ref(false)
const selectedPermission = ref<PermissionResponse | null>(null)
const isSubmitting = ref(false)
const groupByResource = ref(true)

// Form state
const formState = ref<{
  name: string
  description: string
  resource: string
  action: string
}>({
  name: '',
  description: '',
  resource: '',
  action: ''
})

// Fetch permissions
const {
  data: permissionsData,
  pending,
  refresh: refreshPermissions
} = await useApiFetch<PermissionResponse[]>('/admin/permissions', {
  query: { skip: 0, limit: 100 }
})

const permissions = computed(() => permissionsData.value || [])

// Group permissions by resource
const groupedPermissions = computed(() => {
  if (!groupByResource.value) {
    return null
  }

  const groups: Record<string, PermissionResponse[]> = {}
  permissions.value.forEach((p) => {
    if (!groups[p.resource]) {
      groups[p.resource] = []
    }
    groups[p.resource].push(p)
  })
  return groups
})

// Available actions for dropdown
const availableActions = computed(() => [
  { label: t('permissions.actions.create'), value: 'create' },
  { label: t('permissions.actions.read'), value: 'read' },
  { label: t('permissions.actions.update'), value: 'update' },
  { label: t('permissions.actions.delete'), value: 'delete' },
  { label: t('permissions.actions.manage'), value: 'manage' }
])

// Get unique resources from existing permissions
const availableResources = computed(() => {
  const resources = new Set(permissions.value.map(p => p.resource))
  return Array.from(resources).map(r => ({ label: r, value: r }))
})

// Define columns
const columns = computed<DataTableColumn<PermissionResponse>[]>(() => [
  {
    id: 'name',
    key: 'name',
    label: t('permissions.name'),
    sortable: true,
    filterable: true,
    filterType: 'text'
  },
  {
    id: 'resource',
    key: 'resource',
    label: t('permissions.resource'),
    sortable: true,
    filterable: true,
    filterType: 'select',
    filterOptions: availableResources.value
  },
  {
    id: 'action',
    key: 'action',
    label: t('permissions.action'),
    sortable: true,
    filterable: true,
    filterType: 'select',
    filterOptions: availableActions.value
  },
  {
    id: 'description',
    key: 'description',
    label: t('permissions.description'),
    sortable: false,
    filterable: true,
    filterType: 'text'
  }
])

// Define row actions
const rowActions = computed<DataTableAction<PermissionResponse>[]>(() => [
  {
    id: 'view',
    label: t('common.view'),
    icon: 'i-lucide-eye',
    onClick: (row) => {
      selectedPermission.value = row
      isViewModalOpen.value = true
    }
  },
  {
    id: 'edit',
    label: t('common.edit'),
    icon: 'i-lucide-pencil',
    onClick: (row) => {
      openEditModal(row)
    }
  },
  {
    id: 'delete',
    label: t('common.delete'),
    icon: 'i-lucide-trash-2',
    color: 'error',
    onClick: (row) => {
      selectedPermission.value = row
      isDeleteModalOpen.value = true
    },
    confirm: {
      title: t('permissions.deletePermission'),
      description: t('permissions.deleteConfirm')
    }
  }
])

// Define bulk actions
const bulkActions = computed<DataTableBulkAction<PermissionResponse>[]>(() => [
  {
    id: 'bulk-delete',
    label: t('common.delete'),
    icon: 'i-lucide-trash-2',
    color: 'error',
    minSelection: 1,
    onClick: async (selected) => {
      await bulkDeletePermissions(selected)
    },
    confirm: {
      title: t('permissions.deletePermission'),
      description: t('permissions.bulkDeleteConfirm')
    }
  }
])

// Form handlers
const resetForm = () => {
  formState.value = {
    name: '',
    description: '',
    resource: '',
    action: ''
  }
}

// Auto-generate permission name
const updatePermissionName = () => {
  if (formState.value.resource && formState.value.action) {
    formState.value.name = `${formState.value.resource}:${formState.value.action}`
  }
}

watch(() => formState.value.resource, updatePermissionName)
watch(() => formState.value.action, updatePermissionName)

const openCreateModal = () => {
  resetForm()
  isCreateModalOpen.value = true
}

const openEditModal = (permission: PermissionResponse) => {
  selectedPermission.value = permission
  formState.value = {
    name: permission.name,
    description: permission.description || '',
    resource: permission.resource,
    action: permission.action
  }
  isEditModalOpen.value = true
}

const handleCreate = async () => {
  if (
    !formState.value.name.trim()
    || !formState.value.resource.trim()
    || !formState.value.action.trim()
  ) {
    return
  }

  isSubmitting.value = true
  try {
    const payload: PermissionCreate = {
      name: formState.value.name.trim(),
      description: formState.value.description.trim() || undefined,
      resource: formState.value.resource.trim().toLowerCase(),
      action: formState.value.action.trim().toLowerCase()
    }

    await apiFetch('/admin/permissions', {
      method: 'POST',
      body: payload
    })

    logger.info('Permission created successfully', { name: payload.name })

    toast.add({
      title: t('permissions.createSuccess'),
      color: 'success'
    })

    isCreateModalOpen.value = false
    resetForm()
    refreshPermissions()
  } catch (error) {
    logger.error('Failed to create permission', error as Error)
    toast.add({
      title: t('errors.generic'),
      description: (error as any).data?.detail || t('errors.generic'),
      color: 'error'
    })
  } finally {
    isSubmitting.value = false
  }
}

const openViewModal = (perm: PermissionResponse) => {
  selectedPermission.value = perm
  isViewModalOpen.value = true
}

const handleDeleteFromView = () => {
  isViewModalOpen.value = false
  isDeleteModalOpen.value = true
}

const handleDelete = async () => {
  if (!selectedPermission.value) {
    return
  }

  isSubmitting.value = true
  try {
    await apiFetch(`/admin/permissions/${selectedPermission.value.id}`, {
      method: 'DELETE'
    })

    logger.info('Permission deleted successfully', { permissionId: selectedPermission.value.id })

    toast.add({
      title: t('permissions.deleteSuccess'),
      color: 'success'
    })

    isDeleteModalOpen.value = false
    selectedPermission.value = null
    refreshPermissions()
  } catch (error) {
    logger.error('Failed to delete permission', error as Error)
    toast.add({
      title: t('errors.generic'),
      description: (error as any).data?.detail || t('errors.generic'),
      color: 'error'
    })
  } finally {
    isSubmitting.value = false
  }
}

const handleUpdate = async () => {
  if (!selectedPermission.value || !formState.value.name.trim()) {
    return
  }

  isSubmitting.value = true
  try {
    const payload: PermissionUpdate = {
      name: formState.value.name.trim(),
      description: formState.value.description.trim() || undefined,
      resource: formState.value.resource.trim().toLowerCase(),
      action: formState.value.action.trim().toLowerCase()
    }

    await apiFetch(`/admin/permissions/${selectedPermission.value.id}`, {
      method: 'PATCH',
      body: payload
    })

    logger.info('Permission updated successfully', { permissionId: selectedPermission.value.id })

    toast.add({
      title: t('permissions.updateSuccess'),
      color: 'success'
    })

    isEditModalOpen.value = false
    resetForm()
    refreshPermissions()
  } catch (error) {
    logger.error('Failed to update permission', error as Error)
    toast.add({
      title: t('errors.generic'),
      description: (error as any).data?.detail || t('errors.generic'),
      color: 'error'
    })
  } finally {
    isSubmitting.value = false
  }
}

const handleEditFromView = () => {
  if (selectedPermission.value) {
    isViewModalOpen.value = false
    openEditModal(selectedPermission.value)
  }
}

const bulkDeletePermissions = async (permissions: PermissionResponse[]) => {
  try {
    logger.info('Bulk deleting permissions', { count: permissions.length })

    await Promise.all(
      permissions.map(perm =>
        apiFetch(`/admin/permissions/${perm.id}`, {
          method: 'DELETE'
        })
      )
    )

    logger.info('Permissions deleted successfully', { count: permissions.length })

    toast.add({
      title: t('permissions.bulkDeleteSuccess', { count: permissions.length }),
      color: 'success'
    })

    selectedPermissions.value = []
    refreshPermissions()
  } catch (error) {
    logger.error('Failed to delete permissions', error as Error)

    toast.add({
      title: t('errors.generic'),
      description: (error as any).data?.detail || t('errors.generic'),
      color: 'error'
    })
  }
}

const getActionColor = (action: string) => {
  const colors: Record<string, string> = {
    create: 'success',
    read: 'info',
    update: 'warning',
    delete: 'error',
    manage: 'primary'
  }
  return colors[action] || 'neutral'
}

const getActionIcon = (action: string) => {
  const icons: Record<string, string> = {
    create: 'i-lucide-plus-circle',
    read: 'i-lucide-eye',
    update: 'i-lucide-pencil',
    delete: 'i-lucide-trash-2',
    manage: 'i-lucide-settings'
  }
  return icons[action] || 'i-lucide-key'
}
</script>

<template>
  <div>
    <!-- Page Header -->
    <div class="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
      <div>
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
          {{ t('permissions.pageTitle') }}
        </h1>
        <p class="mt-2 text-gray-600 dark:text-gray-400">
          {{ t('permissions.subtitle') }}
        </p>
      </div>
      <div class="flex items-center gap-3">
        <UButton
          :icon="groupByResource ? 'i-lucide-layout-grid' : 'i-lucide-list'"
          variant="soft"
          color="neutral"
          @click="groupByResource = !groupByResource"
        >
          {{ groupByResource ? t('permissions.ungrouped') : t('permissions.groupByResource') }}
        </UButton>
        <UButton icon="i-lucide-plus" color="primary" @click="openCreateModal">
          {{ t('permissions.createPermission') }}
        </UButton>
      </div>
    </div>

    <!-- Grouped View -->
    <div v-if="groupByResource && groupedPermissions" class="space-y-4">
      <UCard v-for="(perms, resource) in groupedPermissions" :key="resource">
        <template #header>
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-3">
              <div class="p-2 bg-primary-100 dark:bg-primary-900/30 rounded-lg">
                <UIcon name="i-lucide-folder" class="w-5 h-5 text-primary" />
              </div>
              <div>
                <h3 class="text-lg font-semibold capitalize">
                  {{ resource }}
                </h3>
                <p class="text-sm text-gray-500">
                  {{ t('permissions.permissionCount', { count: perms.length }) }}
                </p>
              </div>
            </div>
          </div>
        </template>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <div
            v-for="perm in perms"
            :key="perm.id"
            class="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-800 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors cursor-pointer"
            @click="openViewModal(perm)"
          >
            <div class="flex items-center gap-3">
              <UIcon
                :name="getActionIcon(perm.action)"
                :class="`text-${getActionColor(perm.action)}`"
                class="w-5 h-5"
              />
              <div>
                <p class="font-medium text-sm">
                  {{ perm.action }}
                </p>
                <p v-if="perm.description" class="text-xs text-gray-500 truncate max-w-[150px]">
                  {{ perm.description }}
                </p>
              </div>
            </div>
            <UBadge :color="getActionColor(perm.action)" variant="soft" size="xs">
              {{ perm.action }}
            </UBadge>
          </div>
        </div>
      </UCard>

      <!-- Empty state for grouped view -->
      <UCard v-if="Object.keys(groupedPermissions).length === 0 && !pending">
        <div class="text-center py-8">
          <UIcon name="i-lucide-lock" class="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 class="text-lg font-medium text-gray-900 dark:text-white mb-2">
            {{ t('permissions.noPermissions') }}
          </h3>
          <p class="text-gray-500 mb-4">
            {{ t('permissions.createPermissionDescription') }}
          </p>
          <UButton icon="i-lucide-plus" @click="openCreateModal">
            {{ t('permissions.createPermission') }}
          </UButton>
        </div>
      </UCard>
    </div>

    <!-- Table View -->
    <DataTable
      v-else
      v-model:selected="selectedPermissions"
      :data="permissions"
      :columns="columns"
      :loading="pending"
      :actions="rowActions"
      :bulk-actions="bulkActions"
      selectable
      searchable
      :search-placeholder="t('permissions.searchPermissions')"
      filterable
      exportable
      :empty-message="t('permissions.noPermissions')"
    >
      <!-- Name column -->
      <template #cell-name="{ row }">
        <div class="flex items-center gap-2">
          <UIcon :name="getActionIcon(row.action)" class="w-4 h-4 text-gray-500" />
          <code class="text-sm bg-gray-100 dark:bg-gray-800 px-2 py-0.5 rounded">
            {{ row.name }}
          </code>
        </div>
      </template>

      <!-- Resource column -->
      <template #cell-resource="{ row }">
        <UBadge color="neutral" variant="soft">
          {{ row.resource }}
        </UBadge>
      </template>

      <!-- Action column -->
      <template #cell-action="{ row }">
        <UBadge :color="getActionColor(row.action)" variant="soft">
          {{ row.action }}
        </UBadge>
      </template>

      <!-- Description column -->
      <template #cell-description="{ row }">
        <span class="text-gray-600 dark:text-gray-400">
          {{ row.description || '—' }}
        </span>
      </template>
    </DataTable>

    <!-- Create Permission Modal -->
    <UModal v-model:open="isCreateModalOpen">
      <template #content>
        <UCard>
          <template #header>
            <div class="flex items-center gap-3">
              <div class="p-2 bg-primary-100 dark:bg-primary-900/30 rounded-lg">
                <UIcon name="i-lucide-key-round" class="w-5 h-5 text-primary" />
              </div>
              <div>
                <h3 class="text-lg font-semibold">
                  {{ t('permissions.createPermission') }}
                </h3>
                <p class="text-sm text-gray-500">
                  {{ t('permissions.createPermissionDescription') }}
                </p>
              </div>
            </div>
          </template>

          <div class="space-y-4">
            <div class="grid grid-cols-2 gap-4">
              <UFormField :label="t('permissions.resource')" required>
                <UInput
                  v-model="formState.resource"
                  :placeholder="t('permissions.resourcePlaceholder')"
                  icon="i-lucide-folder"
                  list="resource-suggestions"
                />
                <datalist id="resource-suggestions">
                  <option v-for="res in availableResources" :key="res.value" :value="res.value" />
                </datalist>
              </UFormField>

              <UFormField :label="t('permissions.action')" required>
                <USelect
                  v-model="formState.action"
                  :items="availableActions"
                  :placeholder="t('permissions.actionPlaceholder')"
                  value-key="value"
                />
              </UFormField>
            </div>

            <UFormField :label="t('permissions.name')" required>
              <UInput
                v-model="formState.name"
                :placeholder="t('permissions.namePlaceholder')"
                icon="i-lucide-key"
              />
              <template #help>
                <span class="text-xs text-gray-500">
                  {{ t('permissions.namePlaceholder') }}
                </span>
              </template>
            </UFormField>

            <UFormField :label="t('permissions.description')">
              <UTextarea
                v-model="formState.description"
                :placeholder="t('permissions.descriptionPlaceholder')"
                :rows="2"
              />
            </UFormField>

            <!-- Preview -->
            <div v-if="formState.name" class="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <p class="text-xs font-medium text-gray-500 mb-2">
                Preview
              </p>
              <div class="flex items-center gap-2">
                <code
                  class="text-sm bg-white dark:bg-gray-900 px-2 py-1 rounded border border-gray-200 dark:border-gray-700"
                >
                  {{ formState.name }}
                </code>
                <UBadge
                  v-if="formState.action"
                  :color="getActionColor(formState.action)"
                  variant="soft"
                  size="xs"
                >
                  {{ formState.action }}
                </UBadge>
              </div>
            </div>
          </div>

          <template #footer>
            <div class="flex justify-end gap-3">
              <UButton variant="ghost" @click="isCreateModalOpen = false">
                {{ t('common.cancel') }}
              </UButton>
              <UButton
                color="primary"
                :loading="isSubmitting"
                :disabled="
                  !formState.name.trim() || !formState.resource.trim() || !formState.action.trim()
                "
                @click="handleCreate"
              >
                {{ t('common.create') }}
              </UButton>
            </div>
          </template>
        </UCard>
      </template>
    </UModal>

    <!-- Edit Permission Modal -->
    <UModal v-model:open="isEditModalOpen">
      <template #content>
        <UCard>
          <template #header>
            <div class="flex items-center gap-3">
              <div class="p-2 bg-warning-100 dark:bg-warning-900/30 rounded-lg">
                <UIcon name="i-lucide-key-round" class="w-5 h-5 text-warning" />
              </div>
              <div>
                <h3 class="text-lg font-semibold">
                  {{ t('permissions.editPermission') }}
                </h3>
                <code class="text-sm text-gray-500">{{ selectedPermission?.name }}</code>
              </div>
            </div>
          </template>

          <div class="space-y-4">
            <div class="grid grid-cols-2 gap-4">
              <UFormField :label="t('permissions.resource')" required>
                <UInput
                  v-model="formState.resource"
                  :placeholder="t('permissions.resourcePlaceholder')"
                  icon="i-lucide-folder"
                  list="edit-resource-suggestions"
                />
                <datalist id="edit-resource-suggestions">
                  <option v-for="res in availableResources" :key="res.value" :value="res.value" />
                </datalist>
              </UFormField>

              <UFormField :label="t('permissions.action')" required>
                <USelect
                  v-model="formState.action"
                  :items="availableActions"
                  :placeholder="t('permissions.actionPlaceholder')"
                  value-key="value"
                />
              </UFormField>
            </div>

            <UFormField :label="t('permissions.name')" required>
              <UInput
                v-model="formState.name"
                :placeholder="t('permissions.namePlaceholder')"
                icon="i-lucide-key"
              />
            </UFormField>

            <UFormField :label="t('permissions.description')">
              <UTextarea
                v-model="formState.description"
                :placeholder="t('permissions.descriptionPlaceholder')"
                :rows="2"
              />
            </UFormField>

            <!-- Preview -->
            <div v-if="formState.name" class="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <p class="text-xs font-medium text-gray-500 mb-2">
                Preview
              </p>
              <div class="flex items-center gap-2">
                <code
                  class="text-sm bg-white dark:bg-gray-900 px-2 py-1 rounded border border-gray-200 dark:border-gray-700"
                >
                  {{ formState.name }}
                </code>
                <UBadge
                  v-if="formState.action"
                  :color="getActionColor(formState.action)"
                  variant="soft"
                  size="xs"
                >
                  {{ formState.action }}
                </UBadge>
              </div>
            </div>
          </div>

          <template #footer>
            <div class="flex justify-end gap-3">
              <UButton variant="ghost" @click="isEditModalOpen = false">
                {{ t('common.cancel') }}
              </UButton>
              <UButton
                color="primary"
                :loading="isSubmitting"
                :disabled="
                  !formState.name.trim() || !formState.resource.trim() || !formState.action.trim()
                "
                @click="handleUpdate"
              >
                {{ t('common.save') }}
              </UButton>
            </div>
          </template>
        </UCard>
      </template>
    </UModal>

    <!-- View Permission Modal -->
    <UModal v-model:open="isViewModalOpen">
      <template #content>
        <UCard v-if="selectedPermission">
          <template #header>
            <div class="flex items-center gap-3">
              <div
                :class="`p-2 bg-${getActionColor(selectedPermission.action)}-100 dark:bg-${getActionColor(selectedPermission.action)}-900/30 rounded-lg`"
              >
                <UIcon
                  :name="getActionIcon(selectedPermission.action)"
                  :class="`w-5 h-5 text-${getActionColor(selectedPermission.action)}`"
                />
              </div>
              <div>
                <h3 class="text-lg font-semibold">
                  {{ t('permissions.permissionDetails') }}
                </h3>
                <code class="text-sm text-gray-500">{{ selectedPermission.name }}</code>
              </div>
            </div>
          </template>

          <div class="space-y-4">
            <div class="grid grid-cols-2 gap-4">
              <div>
                <h4 class="text-sm font-medium text-gray-500 mb-1">
                  {{ t('permissions.resource') }}
                </h4>
                <UBadge color="neutral" variant="soft" size="lg">
                  {{ selectedPermission.resource }}
                </UBadge>
              </div>
              <div>
                <h4 class="text-sm font-medium text-gray-500 mb-1">
                  {{ t('permissions.action') }}
                </h4>
                <UBadge :color="getActionColor(selectedPermission.action)" variant="soft" size="lg">
                  {{ selectedPermission.action }}
                </UBadge>
              </div>
            </div>

            <div v-if="selectedPermission.description">
              <h4 class="text-sm font-medium text-gray-500 mb-1">
                {{ t('permissions.description') }}
              </h4>
              <p class="text-gray-900 dark:text-white">
                {{ selectedPermission.description }}
              </p>
            </div>

            <div class="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <h4 class="text-sm font-medium text-gray-500 mb-2">
                {{ t('permissions.name') }}
              </h4>
              <code
                class="text-sm bg-white dark:bg-gray-900 px-3 py-1.5 rounded border border-gray-200 dark:border-gray-700 block"
              >
                {{ selectedPermission.name }}
              </code>
            </div>
          </div>

          <template #footer>
            <div class="flex justify-between">
              <UButton
                variant="soft"
                color="error"
                icon="i-lucide-trash-2"
                @click="handleDeleteFromView"
              >
                {{ t('common.delete') }}
              </UButton>
              <div class="flex gap-3">
                <UButton variant="ghost" @click="isViewModalOpen = false">
                  {{ t('common.close') }}
                </UButton>
                <UButton color="primary" icon="i-lucide-pencil" @click="handleEditFromView">
                  {{ t('common.edit') }}
                </UButton>
              </div>
            </div>
          </template>
        </UCard>
      </template>
    </UModal>

    <!-- Delete Confirmation Modal -->
    <UModal v-model:open="isDeleteModalOpen">
      <template #content>
        <UCard>
          <template #header>
            <div class="flex items-center gap-3">
              <div class="p-2 bg-error-100 dark:bg-error-900/30 rounded-lg">
                <UIcon name="i-lucide-alert-triangle" class="w-5 h-5 text-error" />
              </div>
              <div>
                <h3 class="text-lg font-semibold">
                  {{ t('permissions.deletePermission') }}
                </h3>
                <code class="text-sm text-gray-500">{{ selectedPermission?.name }}</code>
              </div>
            </div>
          </template>

          <p class="text-gray-600 dark:text-gray-400">
            {{ t('permissions.deleteConfirm') }}
          </p>

          <template #footer>
            <div class="flex justify-end gap-3">
              <UButton variant="ghost" @click="isDeleteModalOpen = false">
                {{ t('common.cancel') }}
              </UButton>
              <UButton color="error" :loading="isSubmitting" @click="handleDelete">
                {{ t('common.delete') }}
              </UButton>
            </div>
          </template>
        </UCard>
      </template>
    </UModal>
  </div>
</template>
