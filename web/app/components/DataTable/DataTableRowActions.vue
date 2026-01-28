<template>
    <UDropdownMenu :items="menuItems">
        <UButton variant="ghost" color="neutral" icon="i-lucide-more-horizontal" size="sm" />
    </UDropdownMenu>
</template>

<script setup lang="ts" generic="T extends Record<string, any>">
import type { DataTableAction } from '~/types/datatable'

const props = defineProps<{
    row: T
    actions: DataTableAction<T>[]
}>()

const emit = defineEmits<{
    (e: 'action', action: DataTableAction<T>, row: T): void
}>()

const menuItems = computed(() => [
    props.actions.map(action => ({
        label: action.label,
        icon: action.icon,
        disabled: action.disabled ? action.disabled(props.row) : false,
        click: () => emit('action', action, props.row)
    }))
])
</script>
