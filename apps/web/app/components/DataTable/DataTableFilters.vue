<script setup lang="ts">
import type { DataTableColumn, FilterCondition, FilterOperator } from '~/types/datatable'

interface NewFilterState {
  column: string
  operator: FilterOperator | undefined
  value: string | number | boolean | null
}

interface OperatorOption {
  label: string
  value: FilterOperator
}

// interface ColumnOption {
//   label: string
//   value: string
// }

interface Props {
  columns: DataTableColumn[]
  filters: FilterCondition[]
}

interface Emits {
  (e: 'add', filter: FilterCondition): void
  (e: 'remove', column: string): void
  (e: 'clear'): void
  (e: 'close'): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

const { t } = useI18n()

// New filter state
const newFilter = reactive<NewFilterState>({
  column: '',
  operator: undefined,
  value: ''
})

// Computed properties
const columnOptions = computed(() => {
  const options = props.columns.map(col => ({
    label: col.label,
    value: col.id
  }))
  console.log('Column options:', options, 'from columns:', props.columns)
  return options
})

const selectedColumn = computed<DataTableColumn | undefined>(() =>
  props.columns.find(c => c.id === newFilter.column)
)

const selectedColumnType = computed<string>(() => selectedColumn.value?.filterType || 'text')

const hasActiveFilters = computed<boolean>(() => props.filters.length > 0)

const operatorOptions = computed<OperatorOption[]>(() => {
  const type = selectedColumnType.value

  if (type === 'boolean') {
    return [{ label: t('datatable.operators.equals'), value: 'equals' }]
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

const valueInputComponent = computed(() => {
  const type = selectedColumnType.value
  if (['select', 'boolean'].includes(type)) {
    return resolveComponent('USelect')
  }
  return resolveComponent('UInput')
})

const valueInputOptions = computed(() => {
  const type = selectedColumnType.value
  if (type === 'select') {
    return selectedColumn.value?.filterOptions || []
  }
  if (type === 'boolean') {
    return booleanOptions.value
  }
  return undefined
})

const valueInputType = computed<string | undefined>(() => {
  const type = selectedColumnType.value
  if (type === 'date') {
    return 'date'
  }
  if (type === 'number') {
    return 'number'
  }
  return undefined
})

const valueInputPlaceholder = computed<string>(() => {
  const type = selectedColumnType.value
  if (['select', 'boolean'].includes(type)) {
    return t('datatable.selectValue')
  }
  return t('datatable.enterValue')
})

const isValueInputDisabled = computed<boolean>(() => !newFilter.operator)

const canAddFilter = computed<boolean>(() => {
  if (!newFilter.column || !newFilter.operator) {
    return false
  }
  if (['isEmpty', 'isNotEmpty'].includes(newFilter.operator)) {
    return true
  }
  return newFilter.value !== '' && newFilter.value != null
})

// Watchers
watch(
  () => newFilter.column,
  () => {
    resetOperatorAndValue()
  }
)

watch(
  () => newFilter.operator,
  (newOp) => {
    if (newOp && ['isEmpty', 'isNotEmpty'].includes(newOp)) {
      newFilter.value = null
    }
  }
)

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

function formatFilterValue(filter: FilterCondition): string {
  if (filter.value === null || filter.value === undefined) {
    return '-'
  }

  const column = props.columns.find(c => c.id === filter.column)

  if (column?.filterType === 'boolean') {
    return filter.value ? t('common.yes') : t('common.no')
  }

  if (column?.filterType === 'select' && column.filterOptions) {
    const option = column.filterOptions.find(opt => opt.value === filter.value)
    return option?.label || String(filter.value)
  }

  return String(filter.value)
}

function resetOperatorAndValue(): void {
  newFilter.operator = undefined
  newFilter.value = ''
}

function resetForm(): void {
  newFilter.column = ''
  newFilter.operator = undefined
  newFilter.value = ''
}

function handleAddFilter(): void {
  if (!canAddFilter.value) {
    return
  }

  emit('add', {
    column: newFilter.column,
    operator: newFilter.operator as FilterOperator,
    value: newFilter.value
  })

  resetForm()
}

function handleRemoveFilter(column: string): void {
  emit('remove', column)
}

function handleClearAll(): void {
  emit('clear')
}

function handleClose(): void {
  emit('close')
}
</script>

<template>
  <div
    class="data-table-filters bg-gray-50 dark:bg-gray-900 rounded-lg p-4 mb-4 border border-gray-200 dark:border-gray-800"
  >
    <div class="flex items-center justify-between mb-4">
      <h4 class="font-medium text-gray-900 dark:text-white">
        {{ $t('datatable.advancedFilters') }}
      </h4>
      <UButton
        variant="ghost"
        color="neutral"
        icon="i-lucide-x"
        size="sm"
        @click="handleClose"
      />
    </div>

    <!-- Active filters -->
    <div v-if="hasActiveFilters" class="flex flex-wrap gap-2 mb-4">
      <UBadge
        v-for="filter in filters"
        :key="filter.column"
        color="primary"
        variant="soft"
        class="px-3 py-1.5"
      >
        <span class="font-medium">{{ getColumnLabel(filter.column) }}</span>
        <span class="mx-1 text-gray-500">{{ getOperatorLabel(filter.operator) }}</span>
        <span>{{ formatFilterValue(filter) }}</span>
        <button
          class="ms-2 hover:text-red-500 transition-colors"
          :aria-label="$t('datatable.removeFilter')"
          @click="handleRemoveFilter(filter.column)"
        >
          <UIcon name="i-lucide-x" class="w-3 h-3" />
        </button>
      </UBadge>

      <UButton
        variant="link"
        color="neutral"
        size="xs"
        @click="handleClearAll"
      >
        {{ $t('datatable.clearAll') }}
      </UButton>
    </div>

    <!-- Add new filter -->
    <div class="grid grid-cols-1 sm:grid-cols-4 gap-3">
      <!-- Column select -->
      <USelectMenu
        v-model="newFilter.column"
        value-key="value"
        :items="columnOptions"
        :placeholder="$t('datatable.selectColumn')"
      />

      <!-- Operator select -->
      <USelectMenu
        v-model="newFilter.operator"
        value-key="value"
        :items="operatorOptions"
        :placeholder="$t('datatable.selectOperator')"
        :disabled="!newFilter.column"
      />

      <!-- Value input -->
      <div class="relative">
        <component
          :is="valueInputComponent"
          v-model="newFilter.value"
          :options="valueInputOptions"
          :placeholder="valueInputPlaceholder"
          :type="valueInputType"
          :disabled="isValueInputDisabled"
        />
      </div>

      <!-- Add button -->
      <UButton icon="i-lucide-plus" :disabled="!canAddFilter" @click="handleAddFilter">
        {{ $t('datatable.addFilter') }}
      </UButton>
    </div>
  </div>
</template>
