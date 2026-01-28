<template>
    <div
        class="data-table-filters bg-gray-50 dark:bg-gray-900 rounded-lg p-4 mb-4 border border-gray-200 dark:border-gray-800">
        <div class="flex items-center justify-between mb-4">
            <h4 class="font-medium text-gray-900 dark:text-white">
                {{ $t('datatable.advancedFilters') }}
            </h4>
            <UButton variant="ghost" color="neutral" icon="i-lucide-x" size="sm" @click="$emit('close')" />
        </div>

        <!-- Active filters -->
        <div v-if="filters.length" class="flex flex-wrap gap-2 mb-4">
            <UBadge v-for="filter in filters" :key="filter.column" color="primary" variant="soft" class="px-3 py-1.5">
                <span class="font-medium">{{ getColumnLabel(filter.column) }}</span>
                <span class="mx-1 text-gray-500">{{ getOperatorLabel(filter.operator) }}</span>
                <span>{{ filter.value }}</span>
                <button class="ms-2 hover:text-red-500 transition-colors" @click="$emit('remove', filter.column)">
                    <UIcon name="i-lucide-x" class="w-3 h-3" />
                </button>
            </UBadge>

            <UButton variant="link" color="neutral" size="xs" @click="$emit('clear')">
                {{ $t('datatable.clearAll') }}
            </UButton>
        </div>

        <!-- Add new filter -->
        <div class="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <!-- Column select -->
            <USelect v-model="newFilter.column" :options="columnOptions" :placeholder="$t('datatable.selectColumn')" />

            <!-- Operator select -->
            <USelect v-model="newFilter.operator" :options="operatorOptions"
                :placeholder="$t('datatable.selectOperator')" :disabled="!newFilter.column" />

            <!-- Value input -->
            <div class="relative">
                <template v-if="selectedColumnType === 'select'">
                    <USelect v-model="newFilter.value" :options="selectedColumn?.filterOptions || []"
                        :placeholder="$t('datatable.selectValue')" :disabled="!newFilter.operator" />
                </template>
                <template v-else-if="selectedColumnType === 'boolean'">
                    <USelect v-model="newFilter.value" :options="booleanOptions"
                        :placeholder="$t('datatable.selectValue')" :disabled="!newFilter.operator" />
                </template>
                <template v-else-if="selectedColumnType === 'date'">
                    <UInput v-model="newFilter.value" type="date" :placeholder="$t('datatable.enterValue')"
                        :disabled="!newFilter.operator" />
                </template>
                <template v-else-if="selectedColumnType === 'number'">
                    <UInput v-model="newFilter.value" type="number" :placeholder="$t('datatable.enterValue')"
                        :disabled="!newFilter.operator" />
                </template>
                <template v-else>
                    <UInput v-model="newFilter.value" :placeholder="$t('datatable.enterValue')"
                        :disabled="!newFilter.operator" />
                </template>
            </div>

            <!-- Add button -->
            <UButton icon="i-lucide-plus" :disabled="!canAddFilter" @click="handleAddFilter">
                {{ $t('datatable.addFilter') }}
            </UButton>
        </div>
    </div>
</template>

<script setup lang="ts">
import type { DataTableColumn, FilterCondition, FilterOperator } from '~/types/datatable'

const props = defineProps<{
    columns: DataTableColumn[]
    filters: FilterCondition[]
}>()

const emit = defineEmits<{
    (e: 'add', filter: FilterCondition): void
    (e: 'remove', column: string): void
    (e: 'clear'): void
    (e: 'close'): void
}>()

const { t } = useI18n()

// New filter state
const newFilter = reactive<{
    column: string
    operator: FilterOperator | ''
    value: any
}>({
    column: '',
    operator: '',
    value: ''
})

// Computed
const columnOptions = computed(() =>
    props.columns.map(col => ({
        label: col.label,
        value: col.id
    }))
)

const selectedColumn = computed(() =>
    props.columns.find(c => c.id === newFilter.column)
)

const selectedColumnType = computed(() =>
    selectedColumn.value?.filterType || 'text'
)

const operatorOptions = computed(() => {
    const type = selectedColumnType.value

    if (type === 'boolean') {
        return [
            { label: t('datatable.operators.equals'), value: 'equals' }
        ]
    }

    if (type === 'number' || type === 'date') {
        return [
            { label: t('datatable.operators.equals'), value: 'equals' },
            { label: t('datatable.operators.gt'), value: 'gt' },
            { label: t('datatable.operators.gte'), value: 'gte' },
            { label: t('datatable.operators.lt'), value: 'lt' },
            { label: t('datatable.operators.lte'), value: 'lte' },
            { label: t('datatable.operators.between'), value: 'between' }
        ]
    }

    if (type === 'select') {
        return [
            { label: t('datatable.operators.equals'), value: 'equals' },
            { label: t('datatable.operators.in'), value: 'in' },
            { label: t('datatable.operators.notIn'), value: 'notIn' }
        ]
    }

    // Default text operators
    return [
        { label: t('datatable.operators.contains'), value: 'contains' },
        { label: t('datatable.operators.equals'), value: 'equals' },
        { label: t('datatable.operators.startsWith'), value: 'startsWith' },
        { label: t('datatable.operators.endsWith'), value: 'endsWith' },
        { label: t('datatable.operators.isEmpty'), value: 'isEmpty' },
        { label: t('datatable.operators.isNotEmpty'), value: 'isNotEmpty' }
    ]
})

const booleanOptions = computed(() => [
    { label: t('common.yes'), value: true },
    { label: t('common.no'), value: false }
])

const canAddFilter = computed(() => {
    if (!newFilter.column || !newFilter.operator) return false
    if (['isEmpty', 'isNotEmpty'].includes(newFilter.operator)) return true
    return newFilter.value !== '' && newFilter.value != null
})

// Methods
function getColumnLabel(columnId: string): string {
    const column = props.columns.find(c => c.id === columnId)
    return column?.label || columnId
}

function getOperatorLabel(operator: FilterOperator): string {
    const labels: Record<FilterOperator, string> = {
        equals: '=',
        contains: '~',
        startsWith: '^',
        endsWith: '$',
        gt: '>',
        gte: '≥',
        lt: '<',
        lte: '≤',
        between: '↔',
        in: '∈',
        notIn: '∉',
        isEmpty: '∅',
        isNotEmpty: '≠∅'
    }
    return labels[operator] || operator
}

function handleAddFilter() {
    if (!canAddFilter.value) return

    emit('add', {
        column: newFilter.column,
        operator: newFilter.operator as FilterOperator,
        value: newFilter.value
    })

    // Reset form
    newFilter.column = ''
    newFilter.operator = ''
    newFilter.value = ''
}

// Reset operator and value when column changes
watch(() => newFilter.column, () => {
    newFilter.operator = ''
    newFilter.value = ''
})
</script>
