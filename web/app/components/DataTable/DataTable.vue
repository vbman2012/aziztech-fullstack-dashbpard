<template>
    <div class="data-table" :class="tableClasses">
        <!-- Toolbar -->
        <div class="data-table-toolbar flex flex-col sm:flex-row gap-4 mb-4">
            <!-- Left side: Search and filters -->
            <div class="flex flex-1 flex-wrap gap-2">
                <!-- Search -->
                <UInput v-if="searchable" v-model="searchValue" :placeholder="$t('datatable.search')"
                    icon="i-lucide-search" class="w-full sm:w-64" @input="onSearchInput" />

                <!-- Filter button -->
                <UButton v-if="filterable" variant="outline" color="neutral" icon="i-lucide-filter"
                    :label="activeFiltersCount > 0 ? `${$t('datatable.filters')} (${activeFiltersCount})` : $t('datatable.filters')"
                    @click="showFilterPanel = !showFilterPanel" />

                <!-- Clear filters -->
                <UButton v-if="activeFiltersCount > 0" variant="ghost" color="neutral" icon="i-lucide-x"
                    :label="$t('datatable.clearFilters')" @click="handleClearFilters" />
            </div>

            <!-- Right side: Actions -->
            <div class="flex flex-wrap gap-2">
                <!-- Bulk actions -->
                <template v-if="hasSelection && bulkActions?.length">
                    <UButton v-for="action in bulkActions" :key="action.id" :color="action.color || 'neutral'"
                        :variant="action.variant || 'outline'" :icon="action.icon"
                        :disabled="action.minSelection ? selectedCount < action.minSelection : false"
                        @click="handleBulkAction(action)">
                        {{ action.label }} ({{ selectedCount }})
                    </UButton>
                </template>

                <!-- Column visibility -->
                <UPopover v-if="columnsToggle">
                    <UButton variant="outline" color="neutral" icon="i-lucide-columns-3">
                        {{ $t('datatable.columns') }}
                    </UButton>

                    <template #content>
                        <div class="p-2 min-w-[180px]">
                            <p class="text-xs font-medium text-gray-500 dark:text-gray-400 mb-2 px-2">
                                {{ $t('datatable.toggleColumns') }}
                            </p>
                            <div class="space-y-1">
                                <label v-for="col in allColumns" :key="col.id"
                                    class="flex items-center gap-2 px-2 py-1.5 rounded hover:bg-gray-100 dark:hover:bg-gray-800 cursor-pointer">
                                    <UCheckbox :model-value="col.visible !== false"
                                        @update:model-value="handleToggleColumn(col.id)" />
                                    <span class="text-sm">{{ col.label }}</span>
                                </label>
                            </div>
                        </div>
                    </template>
                </UPopover>

                <!-- Export -->
                <UPopover v-if="exportable">
                    <UButton variant="outline" color="neutral" icon="i-lucide-download">
                        {{ $t('datatable.export') }}
                    </UButton>

                    <template #content>
                        <div class="p-2 min-w-[160px]">
                            <button
                                class="w-full flex items-center gap-2 px-3 py-2 text-sm rounded hover:bg-gray-100 dark:hover:bg-gray-800"
                                @click="handleExport('csv')">
                                <UIcon name="i-lucide-file-text" class="w-4 h-4" />
                                {{ $t('datatable.exportCsv') }}
                            </button>
                            <button
                                class="w-full flex items-center gap-2 px-3 py-2 text-sm rounded hover:bg-gray-100 dark:hover:bg-gray-800"
                                @click="handleExport('json')">
                                <UIcon name="i-lucide-file-json" class="w-4 h-4" />
                                {{ $t('datatable.exportJson') }}
                            </button>
                            <template v-if="hasSelection">
                                <hr class="my-2 border-gray-200 dark:border-gray-700" />
                                <button
                                    class="w-full flex items-center gap-2 px-3 py-2 text-sm rounded hover:bg-gray-100 dark:hover:bg-gray-800"
                                    @click="handleExport('csv', true)">
                                    <UIcon name="i-lucide-check-square" class="w-4 h-4" />
                                    {{ $t('datatable.exportSelected') }}
                                </button>
                            </template>
                        </div>
                    </template>
                </UPopover>

                <!-- Import -->
                <UButton v-if="importable" variant="outline" color="neutral" icon="i-lucide-upload"
                    @click="triggerImport">
                    {{ $t('datatable.import') }}
                </UButton>
                <input ref="importInput" type="file" class="hidden" accept=".csv,.json" @change="handleImport" />

                <!-- Slot for custom actions -->
                <slot name="actions" />
            </div>
        </div>

        <!-- Filter panel -->
        <Transition name="slide-down">
            <DataTableFilters v-if="showFilterPanel && filterable" :columns="filterableColumns" :filters="filters"
                @add="handleAddFilter" @remove="handleRemoveFilter" @clear="handleClearFilters"
                @close="showFilterPanel = false" />
        </Transition>

        <!-- Table -->
        <div class="data-table-wrapper overflow-x-auto rounded-lg border border-gray-200 dark:border-gray-800">
            <table class="w-full text-sm">
                <!-- Header -->
                <thead class="bg-gray-50 dark:bg-gray-900" :class="{ 'sticky top-0 z-10': stickyHeader }">
                    <tr>
                        <!-- Selection checkbox -->
                        <th v-if="selectable" class="w-12 px-4 py-3">
                            <UCheckbox :model-value="selectAllState" :indeterminate="indeterminateState"
                                @update:model-value="handleSelectAll" />
                        </th>

                        <!-- Data columns -->
                        <th v-for="col in visibleColumns" :key="col.id"
                            class="px-4 py-3 text-start font-medium text-gray-600 dark:text-gray-400" :class="{
                                'cursor-pointer hover:text-gray-900 dark:hover:text-white': col.sortable !== false && sortable,
                                [`text-${col.align}`]: col.align
                            }" :style="col.width ? { width: col.width } : {}"
                            @click="col.sortable !== false && sortable && handleSort(col.id)">
                            <div class="flex items-center gap-1">
                                <span>{{ col.label }}</span>
                                <template v-if="col.sortable !== false && sortable">
                                    <UIcon v-if="sort.column === col.id"
                                        :name="sort.direction === 'asc' ? 'i-lucide-arrow-up' : 'i-lucide-arrow-down'"
                                        class="w-4 h-4" />
                                    <UIcon v-else name="i-lucide-arrow-up-down" class="w-4 h-4 opacity-30" />
                                </template>
                            </div>
                        </th>

                        <!-- Actions column -->
                        <th v-if="actions?.length" class="w-20 px-4 py-3" />
                    </tr>
                </thead>

                <!-- Body -->
                <tbody class="divide-y divide-gray-200 dark:divide-gray-800">
                    <!-- Loading state -->
                    <template v-if="loading">
                        <tr v-for="i in pageSize" :key="`skeleton-${i}`">
                            <td v-if="selectable" class="px-4 py-3">
                                <USkeleton class="h-4 w-4" />
                            </td>
                            <td v-for="col in visibleColumns" :key="`skeleton-${i}-${col.id}`" class="px-4 py-3">
                                <USkeleton class="h-4 w-full" />
                            </td>
                            <td v-if="actions?.length" class="px-4 py-3">
                                <USkeleton class="h-8 w-8" />
                            </td>
                        </tr>
                    </template>

                    <!-- Empty state -->
                    <template v-else-if="!paginatedData.length">
                        <tr>
                            <td :colspan="totalColumns" class="px-4 py-12 text-center">
                                <div class="flex flex-col items-center gap-3">
                                    <UIcon :name="emptyIcon || 'i-lucide-inbox'"
                                        class="w-12 h-12 text-gray-300 dark:text-gray-600" />
                                    <p class="text-gray-500 dark:text-gray-400">
                                        {{ emptyText || $t('datatable.noData') }}
                                    </p>
                                    <UButton v-if="activeFiltersCount > 0" variant="link" @click="handleClearFilters">
                                        {{ $t('datatable.clearFilters') }}
                                    </UButton>
                                </div>
                            </td>
                        </tr>
                    </template>

                    <!-- Data rows -->
                    <template v-else>
                        <tr v-for="(row, index) in paginatedData" :key="getRowKeyValue(row)"
                            class="bg-white dark:bg-gray-950 transition-colors" :class="{
                                'hover:bg-gray-50 dark:hover:bg-gray-900': hoverable,
                                'bg-gray-50 dark:bg-gray-900/50': striped && index % 2 === 1,
                                'bg-primary-50 dark:bg-primary-900/20': isSelected(row)
                            }" @click="$emit('row-click', row, index)" @dblclick="$emit('row-dblclick', row, index)">
                            <!-- Selection checkbox -->
                            <td v-if="selectable" class="px-4 py-3" @click.stop>
                                <UCheckbox :model-value="isSelected(row)"
                                    @update:model-value="handleToggleSelect(row)" />
                            </td>

                            <!-- Data cells -->
                            <td v-for="col in visibleColumns" :key="`${getRowKeyValue(row)}-${col.id}`"
                                class="px-4 py-3" :class="{
                                    [`text-${col.align}`]: col.align,
                                    'py-2': compact
                                }">
                                <!-- Custom slot for cell -->
                                <slot :name="`cell-${col.id}`" :row="row" :value="getCellValue(row, col)"
                                    :index="index">
                                    <!-- Custom slot for column (legacy) -->
                                    <slot :name="`${col.id}-data`" :row="row" :value="getCellValue(row, col)"
                                        :index="index">
                                        <!-- Default render -->
                                        <template v-if="col.render">
                                            {{ col.render(getCellValue(row, col), row, index) }}
                                        </template>
                                        <template v-else>
                                            {{ getCellValue(row, col) ?? '-' }}
                                        </template>
                                    </slot>
                                </slot>
                            </td>

                            <!-- Actions cell -->
                            <td v-if="actions?.length" class="px-4 py-3" @click.stop>
                                <DataTableRowActions :row="row" :actions="getVisibleActions(row)"
                                    @action="handleRowAction" />
                            </td>
                        </tr>
                    </template>
                </tbody>
            </table>
        </div>

        <!-- Pagination -->
        <div v-if="paginated"
            class="data-table-pagination flex flex-col sm:flex-row items-center justify-between gap-4 mt-4">
            <!-- Info -->
            <div class="text-sm text-gray-500 dark:text-gray-400">
                <template v-if="hasSelection">
                    {{ $t('datatable.selectedCount', { count: selectedCount }) }} •
                </template>
                {{ $t('datatable.showing', {
                    from: pagination.total === 0 ? 0 : (pagination.page - 1) * pagination.pageSize + 1,
                    to: Math.min(pagination.page * pagination.pageSize, pagination.total),
                    total: pagination.total
                }) }}
            </div>

            <div class="flex items-center gap-4">
                <!-- Page size -->
                <div class="flex items-center gap-2">
                    <span class="text-sm text-gray-500 dark:text-gray-400">
                        {{ $t('datatable.rowsPerPage') }}
                    </span>
                    <USelect :model-value="pagination.pageSize" :options="pageSizeOptionsComputed" class="w-20"
                        @update:model-value="handlePageSizeChange" />
                </div>

                <!-- Pagination controls -->
                <div class="flex items-center gap-1">
                    <UButton variant="ghost" color="neutral" icon="i-lucide-chevrons-left"
                        :disabled="pagination.page === 1" @click="handleSetPage(1)" />
                    <UButton variant="ghost" color="neutral" icon="i-lucide-chevron-left"
                        :disabled="pagination.page === 1" @click="handleSetPage(pagination.page - 1)" />

                    <span class="px-3 text-sm text-gray-600 dark:text-gray-400">
                        {{ $t('datatable.pageOf', { page: pagination.page, total: pagination.totalPages || 1 }) }}
                    </span>

                    <UButton variant="ghost" color="neutral" icon="i-lucide-chevron-right"
                        :disabled="pagination.page >= pagination.totalPages"
                        @click="handleSetPage(pagination.page + 1)" />
                    <UButton variant="ghost" color="neutral" icon="i-lucide-chevrons-right"
                        :disabled="pagination.page >= pagination.totalPages"
                        @click="handleSetPage(pagination.totalPages)" />
                </div>
            </div>
        </div>

        <!-- Import Modal -->
        <UModal v-model="showImportModal">
            <UCard>
                <template #header>
                    <h3 class="text-lg font-semibold">{{ $t('datatable.importResults') }}</h3>
                </template>

                <div class="space-y-4">
                    <div class="grid grid-cols-2 gap-4">
                        <div class="p-4 bg-gray-50 dark:bg-gray-900 rounded-lg">
                            <p class="text-2xl font-bold text-gray-900 dark:text-white">{{ importResult?.totalRows || 0
                                }}</p>
                            <p class="text-sm text-gray-500">{{ $t('datatable.totalRows') }}</p>
                        </div>
                        <div class="p-4 bg-green-50 dark:bg-green-900/20 rounded-lg">
                            <p class="text-2xl font-bold text-green-600">{{ importResult?.importedRows || 0 }}</p>
                            <p class="text-sm text-gray-500">{{ $t('datatable.importedRows') }}</p>
                        </div>
                    </div>

                    <div v-if="importResult?.errors?.length" class="space-y-2">
                        <p class="font-medium text-red-600">{{ $t('datatable.importErrors') }}:</p>
                        <div class="max-h-40 overflow-y-auto space-y-1">
                            <p v-for="error in importResult.errors" :key="error.row" class="text-sm text-red-600">
                                {{ $t('datatable.rowError', { row: error.row, message: error.message }) }}
                            </p>
                        </div>
                    </div>
                </div>

                <template #footer>
                    <div class="flex justify-end">
                        <UButton @click="showImportModal = false">
                            {{ $t('common.close') }}
                        </UButton>
                    </div>
                </template>
            </UCard>
        </UModal>
    </div>
</template>

<script setup lang="ts" generic="T extends Record<string, any>">
import type {
    DataTableColumn,
    DataTableAction,
    DataTableBulkAction,
    FilterCondition,
    ExportFormat,
    ImportResult
} from '~/types/datatable'

// Props
const props = withDefaults(defineProps<{
    data: T[]
    columns: DataTableColumn<T>[]
    rowKey?: keyof T | ((row: T) => string | number)
    loading?: boolean
    emptyText?: string
    emptyIcon?: string
    searchable?: boolean
    filterable?: boolean
    sortable?: boolean
    selectable?: boolean
    paginated?: boolean
    exportable?: boolean
    importable?: boolean
    columnsToggle?: boolean
    pageSize?: number
    pageSizeOptions?: number[]
    actions?: DataTableAction<T>[]
    bulkActions?: DataTableBulkAction<T>[]
    serverSide?: boolean
    total?: number
    striped?: boolean
    hoverable?: boolean
    bordered?: boolean
    compact?: boolean
    stickyHeader?: boolean
}>(), {
    rowKey: 'id' as any,
    loading: false,
    searchable: true,
    filterable: true,
    sortable: true,
    selectable: true,
    paginated: true,
    exportable: true,
    importable: false,
    columnsToggle: true,
    pageSize: 10,
    pageSizeOptions: () => [5, 10, 25, 50, 100],
    striped: false,
    hoverable: true,
    bordered: false,
    compact: false,
    stickyHeader: false
})

// Emits
const emit = defineEmits<{
    (e: 'row-click', row: T, index: number): void
    (e: 'row-dblclick', row: T, index: number): void
    (e: 'update:page', page: number): void
    (e: 'update:pageSize', size: number): void
    (e: 'update:search', search: string): void
    (e: 'update:sort', sort: { column: string | null; direction: 'asc' | 'desc' | null }): void
    (e: 'update:filters', filters: FilterCondition[]): void
    (e: 'update:selected', selected: T[]): void
    (e: 'export', format: ExportFormat, selectedOnly: boolean): void
    (e: 'import', result: ImportResult): void
}>()

const { t } = useI18n()

// Use composable
const dataRef = computed(() => props.data)
const columnsRef = computed(() => props.columns)
const totalRef = computed(() => props.total)

const {
    search,
    filters,
    sort,
    pagination,
    selection,
    visibleColumns,
    paginatedData,
    hasSelection,
    setSearch,
    addFilter,
    removeFilter,
    clearFilters,
    setSort,
    setPage,
    setPageSize,
    toggleSelect,
    toggleSelectAll,
    clearSelection,
    toggleColumn,
    exportData,
    importData
} = useDataTable({
    data: dataRef,
    columns: columnsRef,
    rowKey: props.rowKey,
    initialPageSize: props.pageSize,
    serverSide: props.serverSide,
    total: totalRef
})

// Local state
const searchValue = ref('')
const showFilterPanel = ref(false)
const showImportModal = ref(false)
const importResult = ref<ImportResult | null>(null)
const importInput = ref<HTMLInputElement | null>(null)

// Computed
const tableClasses = computed(() => ({
    'data-table--bordered': props.bordered,
    'data-table--compact': props.compact
}))

const allColumns = computed(() => props.columns)

const filterableColumns = computed(() =>
    props.columns.filter(col => col.filterable !== false)
)

const activeFiltersCount = computed(() =>
    filters.value.length + (search.value ? 1 : 0)
)

const selectedCount = computed(() => selection.value.selected.length)

const selectAllState = computed(() => selection.value.selectAll)

const indeterminateState = computed(() => selection.value.indeterminate)

const totalColumns = computed(() => {
    let count = visibleColumns.value.length
    if (props.selectable) count++
    if (props.actions?.length) count++
    return count
})

const pageSizeOptionsComputed = computed(() =>
    props.pageSizeOptions.map(size => ({
        label: String(size),
        value: size
    }))
)

// Methods
function getRowKeyValue(row: T): string | number {
    if (typeof props.rowKey === 'function') {
        return props.rowKey(row)
    }
    return row[props.rowKey] as string | number
}

function getCellValue(row: T, col: DataTableColumn<T>): any {
    const keys = String(col.key).split('.')
    let value: any = row
    for (const key of keys) {
        value = value?.[key]
    }
    return value
}

function isSelected(row: T): boolean {
    const key = getRowKeyValue(row)
    return selection.value.selected.some(s => getRowKeyValue(s) === key)
}

function getVisibleActions(row: T): DataTableAction<T>[] {
    return (props.actions || []).filter(action =>
        action.show ? action.show(row) : true
    )
}

// Debounced search
let searchTimeout: NodeJS.Timeout
function onSearchInput() {
    clearTimeout(searchTimeout)
    searchTimeout = setTimeout(() => {
        setSearch(searchValue.value)
        emit('update:search', searchValue.value)
    }, 300)
}

// Event handlers
function handleSort(columnId: string) {
    setSort(columnId)
    emit('update:sort', sort.value)
}

function handleToggleSelect(row: T) {
    toggleSelect(row)
    emit('update:selected', selection.value.selected)
}

function handleSelectAll() {
    toggleSelectAll()
    emit('update:selected', selection.value.selected)
}

function handleAddFilter(filter: FilterCondition) {
    addFilter(filter)
    emit('update:filters', filters.value)
}

function handleRemoveFilter(column: string) {
    removeFilter(column)
    emit('update:filters', filters.value)
}

function handleClearFilters() {
    clearFilters()
    searchValue.value = ''
    emit('update:filters', [])
    emit('update:search', '')
}

function handleSetPage(page: number) {
    setPage(page)
    emit('update:page', page)
}

function handlePageSizeChange(size: number) {
    setPageSize(size)
    emit('update:pageSize', size)
}

function handleToggleColumn(columnId: string) {
    toggleColumn(columnId)
}

function handleExport(format: ExportFormat, selectedOnly = false) {
    exportData({
        format,
        selectedOnly,
        filename: `export-${new Date().toISOString().split('T')[0]}`
    })
    emit('export', format, selectedOnly)
}

function triggerImport() {
    importInput.value?.click()
}

async function handleImport(event: Event) {
    const target = event.target as HTMLInputElement
    const file = target.files?.[0]
    if (!file) return

    const result = await importData(file)
    importResult.value = result
    showImportModal.value = true
    emit('import', result)

    // Reset input
    target.value = ''
}

async function handleRowAction(action: DataTableAction<T>, row: T) {
    if (action.confirm) {
        // You can implement a confirmation dialog here
        const confirmed = window.confirm(action.confirm.description)
        if (!confirmed) return
    }

    await action.onClick(row)
}

async function handleBulkAction(action: DataTableBulkAction<T>) {
    if (action.confirm) {
        const confirmed = window.confirm(action.confirm.description)
        if (!confirmed) return
    }

    await action.onClick(selection.value.selected)
}

// Expose methods
defineExpose({
    clearSelection,
    clearFilters,
    refresh: () => setPage(pagination.value.page)
})
</script>

<style scoped>
.slide-down-enter-active,
.slide-down-leave-active {
    transition: all 0.2s ease;
}

.slide-down-enter-from,
.slide-down-leave-to {
    opacity: 0;
    transform: translateY(-10px);
}

.data-table--bordered .data-table-wrapper {
    border: 1px solid var(--color-gray-200);
}

:deep(.dark) .data-table--bordered .data-table-wrapper {
    border-color: var(--color-gray-800);
}
</style>
