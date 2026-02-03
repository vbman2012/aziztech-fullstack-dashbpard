<script setup lang="ts">
import { ref, computed } from 'vue'
import { useI18n, useApi, useToast, useSeoMeta, definePageMeta } from '#imports'
import { logger } from '~/utils/logger'
import type { RoleResponse, PermissionResponse, RoleCreate, RoleUpdate } from '~/types/api'
import type { DataTableColumn, DataTableAction, DataTableBulkAction } from '~/types/datatable'

definePageMeta({
  middleware: 'auth',
  layout: 'dashboard'
})

const { t } = useI18n()

useSeoMeta({
  title: () => t('roles.pageTitle'),
  description: () => t('roles.subtitle')
})

const { apiFetch, useApiFetch } = useApi()
const toast = useToast()

// State
const selectedRoles = ref<RoleResponse[]>([])
const isCreateModalOpen = ref(false)
const isEditModalOpen = ref(false)
const isDeleteModalOpen = ref(false)
const isViewModalOpen = ref(false)
const selectedRole = ref<RoleResponse | null>(null)
const isSubmitting = ref(false)

// Form state
const formState = ref<{
  name: string
  description: string
  is_default: boolean
  permission_ids: number[]
}>({
  name: '',
  description: '',
  is_default: false,
  permission_ids: []
})

// Fetch roles
const {
  data: rolesData,
  pending: rolesPending,
  refresh: refreshRoles
} = await useApiFetch<RoleResponse[]>('/admin/roles', {
  query: { skip: 0, limit: 100 }
})

// Fetch permissions for assignment
const { data: permissionsData, pending: permissionsPending } = await useApiFetch<
  PermissionResponse[]
>('/admin/permissions', {
  query: { skip: 0, limit: 100 }
})

const roles = computed(() => rolesData.value || [])
const permissions = computed(() => permissionsData.value || [])
const pending = computed(() => rolesPending.value || permissionsPending.value)

// Group permissions by resource for better UX
const groupedPermissions = computed(() => {
  const groups: Record<string, PermissionResponse[]> = {}
  permissions.value.forEach((p) => {
    if (!groups[p.resource]) {
      groups[p.resource] = []
    }
    groups[p.resource].push(p)
  })
  return groups
})

// Define columns
const columns = computed<DataTableColumn<RoleResponse>[]>(() => [
  {
    id: 'name',
    key: 'name',
    label: t('roles.name'),
    sortable: true,
    filterable: true,
    filterType: 'text'
  },
  {
    id: 'description',
    key: 'description',
    label: t('roles.description'),
    sortable: false,
    filterable: true,
    filterType: 'text'
  },
  {
    id: 'is_default',
    key: 'is_default',
    label: t('roles.isDefault'),
    sortable: true,
    filterable: true,
    filterType: 'boolean'
  },
  {
    id: 'permissions',
    key: 'permissions',
    label: t('roles.permissions'),
    sortable: false,
    filterable: false
  }
])

// Define row actions
const rowActions = computed<DataTableAction<RoleResponse>[]>(() => [
  {
    id: 'view',
    label: t('common.view'),
    icon: 'i-lucide-eye',
    onClick: (row) => {
      selectedRole.value = row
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
      selectedRole.value = row
      isDeleteModalOpen.value = true
    },
    confirm: {
      title: t('roles.deleteRole'),
      description: t('roles.deleteConfirm')
    }
  }
])

// Define bulk actions
const bulkActions = computed<DataTableBulkAction<RoleResponse>[]>(() => [
  {
    id: 'bulk-delete',
    label: t('common.delete'),
    icon: 'i-lucide-trash-2',
    color: 'error',
    minSelection: 1,
    onClick: async (selected) => {
      await bulkDeleteRoles(selected)
    },
    confirm: {
      title: t('roles.deleteRole'),
      description: t('roles.bulkDeleteConfirm')
    }
  }
])

// Form handlers
const resetForm = () => {
  formState.value = {
    name: '',
    description: '',
    is_default: false,
    permission_ids: []
  }
}

const openCreateModal = () => {
  resetForm()
  isCreateModalOpen.value = true
}

const openEditModal = (role: RoleResponse) => {
  selectedRole.value = role
  formState.value = {
    name: role.name,
    description: role.description || '',
    is_default: role.is_default,
    permission_ids: role.permissions?.map(p => p.id) || []
  }
  isEditModalOpen.value = true
}

const handleCreate = async () => {
  if (!formState.value.name.trim()) { return }

  isSubmitting.value = true
  try {
    const payload: RoleCreate = {
      name: formState.value.name.trim(),
      description: formState.value.description.trim() || undefined,
      is_default: formState.value.is_default,
      permission_ids: formState.value.permission_ids
    }

    await apiFetch('/admin/roles', {
      method: 'POST',
      body: payload
    })

    logger.info('Role created successfully', { name: payload.name })

    toast.add({
      title: t('roles.createSuccess'),
      color: 'success'
    })

    isCreateModalOpen.value = false
    resetForm()
    refreshRoles()
  } catch (error) {
    logger.error('Failed to create role', error as Error)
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
  if (!selectedRole.value || !formState.value.name.trim()) { return }

  isSubmitting.value = true
  try {
    const payload: RoleUpdate = {
      name: formState.value.name.trim(),
      description: formState.value.description.trim() || undefined,
      is_default: formState.value.is_default,
      permission_ids: formState.value.permission_ids
    }

    await apiFetch(`/admin/roles/${selectedRole.value.id}`, {
      method: 'PATCH',
      body: payload
    })

    logger.info('Role updated successfully', { roleId: selectedRole.value.id })

    toast.add({
      title: t('roles.updateSuccess'),
      color: 'success'
    })

    isEditModalOpen.value = false
    resetForm()
    refreshRoles()
  } catch (error) {
    logger.error('Failed to update role', error as Error)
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
  if (selectedRole.value) {
    isViewModalOpen.value = false
    openEditModal(selectedRole.value)
  }
}

const handleDelete = async () => {
  if (!selectedRole.value) { return }

  // Prevent deleting default role
  if (selectedRole.value.is_default) {
    toast.add({
      title: t('roles.cannotDeleteDefault'),
      color: 'warning'
    })
    isDeleteModalOpen.value = false
    return
  }

  isSubmitting.value = true
  try {
    await apiFetch(`/admin/roles/${selectedRole.value.id}`, {
      method: 'DELETE'
    })

    logger.info('Role deleted successfully', { roleId: selectedRole.value.id })

    toast.add({
      title: t('roles.deleteSuccess'),
      color: 'success'
    })

    isDeleteModalOpen.value = false
    selectedRole.value = null
    refreshRoles()
  } catch (error) {
    logger.error('Failed to delete role', error as Error)
    toast.add({
      title: t('errors.generic'),
      description: (error as any).data?.detail || t('errors.generic'),
      color: 'error'
    })
  } finally {
    isSubmitting.value = false
  }
}

const togglePermission = (permissionId: number) => {
  const index = formState.value.permission_ids.indexOf(permissionId)
  if (index === -1) {
    formState.value.permission_ids.push(permissionId)
  } else {
    formState.value.permission_ids.splice(index, 1)
  }
}

const toggleResourcePermissions = (resource: string) => {
  const resourcePermissions = groupedPermissions.value[resource] || []
  const allSelected = resourcePermissions.every(p =>
    formState.value.permission_ids.includes(p.id)
  )

  if (allSelected) {
    // Remove all permissions from this resource
    formState.value.permission_ids = formState.value.permission_ids.filter(
      id => !resourcePermissions.some(p => p.id === id)
    )
  } else {
    // Add all permissions from this resource
    resourcePermissions.forEach((p) => {
      if (!formState.value.permission_ids.includes(p.id)) {
        formState.value.permission_ids.push(p.id)
      }
    })
  }
}

const isResourceFullySelected = (resource: string) => {
  const resourcePermissions = groupedPermissions.value[resource] || []
  return resourcePermissions.every(p => formState.value.permission_ids.includes(p.id))
}

const isResourcePartiallySelected = (resource: string) => {
  const resourcePermissions = groupedPermissions.value[resource] || []
  const selectedCount = resourcePermissions.filter(p =>
    formState.value.permission_ids.includes(p.id)
  ).length
  return selectedCount > 0 && selectedCount < resourcePermissions.length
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

const groupPermissionsByResource = (perms: PermissionResponse[]) => {
  const groups: Record<string, PermissionResponse[]> = {}
  perms.forEach((p) => {
    if (!groups[p.resource]) {
      groups[p.resource] = []
    }
    groups[p.resource].push(p)
  })
  return groups
}

const bulkDeleteRoles = async (roles: RoleResponse[]) => {
  // Filter out default roles that cannot be deleted
  const deletableRoles = roles.filter(role => !role.is_default)
  const skippedCount = roles.length - deletableRoles.length

  if (skippedCount > 0) {
    toast.add({
      title: t('roles.cannotDeleteDefault'),
      description: t('roles.skippedDefaultRoles', { count: skippedCount }),
      color: 'warning'
    })
  }

  if (deletableRoles.length === 0) {
    return
  }

  try {
    logger.info('Bulk deleting roles', { count: deletableRoles.length })

    await Promise.all(
      deletableRoles.map(role =>
        apiFetch(`/admin/roles/${role.id}`, {
          method: 'DELETE'
        })
      )
    )

    logger.info('Roles deleted successfully', { count: deletableRoles.length })

    toast.add({
      title: t('roles.bulkDeleteSuccess', { count: deletableRoles.length }),
      color: 'success'
    })

    selectedRoles.value = []
    refreshRoles()
  } catch (error) {
    logger.error('Failed to delete roles', error as Error)

    toast.add({
      title: t('errors.generic'),
      description: (error as any).data?.detail || t('errors.generic'),
      color: 'error'
    })
  }
}
</script>

<template>
  <div>
    <!-- Page Header -->
    <div class="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
      <div>
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
          {{ t('roles.pageTitle') }}
        </h1>
        <p class="mt-2 text-gray-600 dark:text-gray-400">
          {{ t('roles.subtitle') }}
        </p>
      </div>
      <UButton icon="i-lucide-plus" color="primary" @click="openCreateModal">
        {{ t('roles.createRole') }}
      </UButton>
    </div>

    <!-- Roles DataTable -->
    <DataTable
      v-model:selected="selectedRoles"
      :data="roles"
      :columns="columns"
      :loading="pending"
      :actions="rowActions"
      :bulk-actions="bulkActions"
      selectable
      searchable
      :search-placeholder="t('roles.searchRoles')"
      filterable
      exportable
      :empty-message="t('roles.noRoles')"
    >
      <!-- Name column with badge for default -->
      <template #cell-name="{ row }">
        <div class="flex items-center gap-2">
          <span class="font-medium">{{ row.name }}</span>
          <UBadge
            v-if="row.is_default"
            color="primary"
            variant="soft"
            size="xs"
          >
            {{ t('roles.isDefault') }}
          </UBadge>
        </div>
      </template>

      <!-- Description column -->
      <template #cell-description="{ row }">
        <span class="text-gray-600 dark:text-gray-400">
          {{ row.description || '—' }}
        </span>
      </template>

      <!-- Is Default column -->
      <template #cell-is_default="{ row }">
        <UIcon
          :name="row.is_default ? 'i-lucide-check-circle' : 'i-lucide-circle'"
          :class="row.is_default ? 'text-success' : 'text-gray-400'"
          class="w-5 h-5"
        />
      </template>

      <!-- Permissions column -->
      <template #cell-permissions="{ row }">
        <div class="flex flex-wrap gap-1">
          <template v-if="row.permissions && row.permissions.length > 0">
            <UBadge
              v-for="perm in row.permissions.slice(0, 3)"
              :key="perm.id"
              :color="getActionColor(perm.action)"
              variant="soft"
              size="xs"
            >
              {{ perm.name }}
            </UBadge>
            <UBadge
              v-if="row.permissions.length > 3"
              color="neutral"
              variant="soft"
              size="xs"
            >
              +{{ row.permissions.length - 3 }}
            </UBadge>
          </template>
          <span v-else class="text-gray-400 text-sm">
            {{ t('roles.noPermissions') }}
          </span>
        </div>
      </template>
    </DataTable>

    <!-- Create Role Modal -->
    <UModal v-model:open="isCreateModalOpen">
      <template #content>
        <UCard>
          <template #header>
            <div class="flex items-center gap-3">
              <div class="p-2 bg-primary-100 dark:bg-primary-900/30 rounded-lg">
                <UIcon name="i-lucide-shield-plus" class="w-5 h-5 text-primary" />
              </div>
              <div>
                <h3 class="text-lg font-semibold">
                  {{ t('roles.createRole') }}
                </h3>
                <p class="text-sm text-gray-500">
                  {{ t('roles.createRoleDescription') }}
                </p>
              </div>
            </div>
          </template>

          <div class="space-y-4">
            <UFormField :label="t('roles.name')" required>
              <UInput
                v-model="formState.name"
                :placeholder="t('roles.roleNamePlaceholder')"
                icon="i-lucide-tag"
              />
            </UFormField>

            <UFormField :label="t('roles.description')">
              <UTextarea
                v-model="formState.description"
                :placeholder="t('roles.roleDescriptionPlaceholder')"
                :rows="2"
              />
            </UFormField>

            <UFormField>
              <UCheckbox v-model="formState.is_default" :label="t('roles.isDefault')" />
              <template #help>
                {{ t('roles.isDefaultHelp') }}
              </template>
            </UFormField>

            <UFormField :label="t('roles.selectPermissions')">
              <div
                class="border border-gray-200 dark:border-gray-700 rounded-lg max-h-64 overflow-y-auto"
              >
                <div
                  v-for="(perms, resource) in groupedPermissions"
                  :key="resource"
                  class="border-b border-gray-200 dark:border-gray-700 last:border-b-0"
                >
                  <div
                    class="flex items-center gap-2 p-3 bg-gray-50 dark:bg-gray-800 cursor-pointer hover:bg-gray-100 dark:hover:bg-gray-700"
                    @click="toggleResourcePermissions(resource)"
                  >
                    <UCheckbox
                      :model-value="isResourceFullySelected(resource)"
                      :indeterminate="isResourcePartiallySelected(resource)"
                      @click.stop
                      @update:model-value="toggleResourcePermissions(resource)"
                    />
                    <UIcon name="i-lucide-folder" class="w-4 h-4 text-gray-500" />
                    <span class="font-medium capitalize">{{ resource }}</span>
                    <UBadge
                      color="neutral"
                      variant="soft"
                      size="xs"
                      class="ms-auto"
                    >
                      {{ perms.length }}
                    </UBadge>
                  </div>
                  <div class="p-2 ps-8 space-y-1">
                    <div
                      v-for="perm in perms"
                      :key="perm.id"
                      class="flex items-center gap-2 p-2 rounded hover:bg-gray-50 dark:hover:bg-gray-800 cursor-pointer"
                      @click="togglePermission(perm.id)"
                    >
                      <UCheckbox
                        :model-value="formState.permission_ids.includes(perm.id)"
                        @click.stop
                        @update:model-value="togglePermission(perm.id)"
                      />
                      <UBadge :color="getActionColor(perm.action)" variant="soft" size="xs">
                        {{ perm.action }}
                      </UBadge>
                      <span class="text-sm">{{ perm.description || perm.name }}</span>
                    </div>
                  </div>
                </div>
              </div>
              <p class="mt-2 text-sm text-gray-500">
                {{ t('roles.selectedPermissions') }}: {{ formState.permission_ids.length }}
              </p>
            </UFormField>
          </div>

          <template #footer>
            <div class="flex justify-end gap-3">
              <UButton variant="ghost" @click="isCreateModalOpen = false">
                {{ t('common.cancel') }}
              </UButton>
              <UButton
                color="primary"
                :loading="isSubmitting"
                :disabled="!formState.name.trim()"
                @click="handleCreate"
              >
                {{ t('common.create') }}
              </UButton>
            </div>
          </template>
        </UCard>
      </template>
    </UModal>

    <!-- Edit Role Modal -->
    <UModal v-model:open="isEditModalOpen">
      <template #content>
        <UCard>
          <template #header>
            <div class="flex items-center gap-3">
              <div class="p-2 bg-warning-100 dark:bg-warning-900/30 rounded-lg">
                <UIcon name="i-lucide-shield" class="w-5 h-5 text-warning" />
              </div>
              <div>
                <h3 class="text-lg font-semibold">
                  {{ t('roles.editRole') }}
                </h3>
                <p class="text-sm text-gray-500">
                  {{ selectedRole?.name }}
                </p>
              </div>
            </div>
          </template>

          <div class="space-y-4">
            <UFormField :label="t('roles.name')" required>
              <UInput
                v-model="formState.name"
                :placeholder="t('roles.roleNamePlaceholder')"
                icon="i-lucide-tag"
              />
            </UFormField>

            <UFormField :label="t('roles.description')">
              <UTextarea
                v-model="formState.description"
                :placeholder="t('roles.roleDescriptionPlaceholder')"
                :rows="2"
              />
            </UFormField>

            <UFormField>
              <UCheckbox v-model="formState.is_default" :label="t('roles.isDefault')" />
              <template #help>
                {{ t('roles.isDefaultHelp') }}
              </template>
            </UFormField>

            <UFormField :label="t('roles.selectPermissions')">
              <div
                class="border border-gray-200 dark:border-gray-700 rounded-lg max-h-64 overflow-y-auto"
              >
                <div
                  v-for="(perms, resource) in groupedPermissions"
                  :key="resource"
                  class="border-b border-gray-200 dark:border-gray-700 last:border-b-0"
                >
                  <div
                    class="flex items-center gap-2 p-3 bg-gray-50 dark:bg-gray-800 cursor-pointer hover:bg-gray-100 dark:hover:bg-gray-700"
                    @click="toggleResourcePermissions(resource)"
                  >
                    <UCheckbox
                      :model-value="isResourceFullySelected(resource)"
                      :indeterminate="isResourcePartiallySelected(resource)"
                      @click.stop
                      @update:model-value="toggleResourcePermissions(resource)"
                    />
                    <UIcon name="i-lucide-folder" class="w-4 h-4 text-gray-500" />
                    <span class="font-medium capitalize">{{ resource }}</span>
                    <UBadge
                      color="neutral"
                      variant="soft"
                      size="xs"
                      class="ms-auto"
                    >
                      {{ perms.length }}
                    </UBadge>
                  </div>
                  <div class="p-2 ps-8 space-y-1">
                    <div
                      v-for="perm in perms"
                      :key="perm.id"
                      class="flex items-center gap-2 p-2 rounded hover:bg-gray-50 dark:hover:bg-gray-800 cursor-pointer"
                      @click="togglePermission(perm.id)"
                    >
                      <UCheckbox
                        :model-value="formState.permission_ids.includes(perm.id)"
                        @click.stop
                        @update:model-value="togglePermission(perm.id)"
                      />
                      <UBadge :color="getActionColor(perm.action)" variant="soft" size="xs">
                        {{ perm.action }}
                      </UBadge>
                      <span class="text-sm">{{ perm.description || perm.name }}</span>
                    </div>
                  </div>
                </div>
              </div>
              <p class="mt-2 text-sm text-gray-500">
                {{ t('roles.selectedPermissions') }}: {{ formState.permission_ids.length }}
              </p>
            </UFormField>
          </div>

          <template #footer>
            <div class="flex justify-end gap-3">
              <UButton variant="ghost" @click="isEditModalOpen = false">
                {{ t('common.cancel') }}
              </UButton>
              <UButton
                color="primary"
                :loading="isSubmitting"
                :disabled="!formState.name.trim()"
                @click="handleUpdate"
              >
                {{ t('common.save') }}
              </UButton>
            </div>
          </template>
        </UCard>
      </template>
    </UModal>

    <!-- View Role Modal -->
    <UModal v-model:open="isViewModalOpen">
      <template #content>
        <UCard v-if="selectedRole">
          <template #header>
            <div class="flex items-center gap-3">
              <div class="p-2 bg-primary-100 dark:bg-primary-900/30 rounded-lg">
                <UIcon name="i-lucide-shield" class="w-5 h-5 text-primary" />
              </div>
              <div>
                <div class="flex items-center gap-2">
                  <h3 class="text-lg font-semibold">
                    {{ selectedRole.name }}
                  </h3>
                  <UBadge
                    v-if="selectedRole.is_default"
                    color="primary"
                    variant="soft"
                    size="xs"
                  >
                    {{ t('roles.isDefault') }}
                  </UBadge>
                </div>
                <p class="text-sm text-gray-500">
                  {{ t('roles.roleDetails') }}
                </p>
              </div>
            </div>
          </template>

          <div class="space-y-4">
            <div v-if="selectedRole.description">
              <h4 class="text-sm font-medium text-gray-500 mb-1">
                {{ t('roles.description') }}
              </h4>
              <p class="text-gray-900 dark:text-white">
                {{ selectedRole.description }}
              </p>
            </div>

            <div>
              <h4 class="text-sm font-medium text-gray-500 mb-2">
                {{ t('roles.permissions') }}
                <UBadge
                  color="neutral"
                  variant="soft"
                  size="xs"
                  class="ms-2"
                >
                  {{ selectedRole.permissions?.length || 0 }}
                </UBadge>
              </h4>
              <div
                v-if="selectedRole.permissions && selectedRole.permissions.length > 0"
                class="space-y-2"
              >
                <div
                  v-for="(perms, resource) in groupPermissionsByResource(selectedRole.permissions)"
                  :key="resource"
                  class="border border-gray-200 dark:border-gray-700 rounded-lg p-3"
                >
                  <div class="flex items-center gap-2 mb-2">
                    <UIcon name="i-lucide-folder" class="w-4 h-4 text-gray-500" />
                    <span class="font-medium capitalize">{{ resource }}</span>
                  </div>
                  <div class="flex flex-wrap gap-1">
                    <UBadge
                      v-for="perm in perms"
                      :key="perm.id"
                      :color="getActionColor(perm.action)"
                      variant="soft"
                      size="xs"
                    >
                      {{ perm.action }}
                    </UBadge>
                  </div>
                </div>
              </div>
              <p v-else class="text-gray-400">
                {{ t('roles.noPermissions') }}
              </p>
            </div>
          </div>

          <template #footer>
            <div class="flex justify-end gap-3">
              <UButton variant="ghost" @click="isViewModalOpen = false">
                {{ t('common.close') }}
              </UButton>
              <UButton color="primary" icon="i-lucide-pencil" @click="handleEditFromView">
                {{ t('common.edit') }}
              </UButton>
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
                  {{ t('roles.deleteRole') }}
                </h3>
                <p class="text-sm text-gray-500">
                  {{ selectedRole?.name }}
                </p>
              </div>
            </div>
          </template>

          <p class="text-gray-600 dark:text-gray-400">
            {{ t('roles.deleteConfirm') }}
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
