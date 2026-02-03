/**
 * useDataTable Composable
 * Provides reactive state management and utilities for DataTable component
 */

import { ref, computed, watch, isRef, unref } from 'vue'
import type { Ref, ComputedRef } from 'vue'
import { useI18n } from '#imports'
import type {
  DataTableColumn,
  SortState,
  SortDirection,
  FilterCondition,
  PaginationState,
  SelectionState,
  ExportOptions,
  ImportOptions,
  ImportResult,
  UseDataTableReturn
} from '~/types/datatable'

export interface UseDataTableOptions<T> {
  data: Ref<T[]> | ComputedRef<T[]>
  columns: Ref<DataTableColumn<T>[]> | DataTableColumn<T>[]
  rowKey?: keyof T | ((row: T) => string | number)
  initialPageSize?: number
  serverSide?: boolean
  total?: Ref<number> | ComputedRef<number>
}

export function useDataTable<T extends Record<string, any>>(
  options: UseDataTableOptions<T>
): UseDataTableReturn<T> {
  const { t } = useI18n()

  // Destructure options
  const {
    data,
    columns: initialColumns,
    rowKey = 'id' as keyof T,
    initialPageSize = 10,
    serverSide = false,
    total: serverTotal
  } = options

  // Reactive state
  const search = ref('')
  const filters = ref<FilterCondition[]>([])
  const sort = ref<SortState>({
    column: null,
    direction: null
  })

  const pagination = ref<PaginationState>({
    page: 1,
    pageSize: initialPageSize,
    total: 0,
    totalPages: 0
  })

  const selection = ref<SelectionState<T>>({
    selected: [],
    selectAll: false,
    indeterminate: false
  }) as Ref<SelectionState<T>>

  // Columns with visibility
  const columnsRef = isRef(initialColumns) ? initialColumns : ref(initialColumns)
  const visibleColumns = computed(() => {
    const cols = columnsRef.value as DataTableColumn<T>[]
    return cols.filter((col) => col.visible !== false)
  })

  // Get row key value
  const getRowKey = (row: T): string | number => {
    if (typeof rowKey === 'function') {
      return rowKey(row)
    }
    return row[rowKey] as string | number
  }

  // Filter data based on search and filters
  const filteredData = computed(() => {
    if (serverSide) {
      return unref(data)
    }

    let result = [...unref(data)]
    const cols = columnsRef.value as DataTableColumn<T>[]

    // Apply search
    if (search.value) {
      const searchLower = search.value.toLowerCase()
      result = result.filter((row: T) => {
        return cols.some((col) => {
          if (col.filterable === false) {
            return false
          }
          const value = row[col.key as keyof T]
          if (value == null) {
            return false
          }
          return String(value).toLowerCase().includes(searchLower)
        })
      })
    }

    // Apply filters
    filters.value.forEach((filter: FilterCondition) => {
      result = result.filter((row: T) => {
        // Find the column to get the correct data key
        const column = cols.find((c) => c.id === filter.column)
        const dataKey = column?.key || filter.column
        const value = row[dataKey as keyof T]
        return applyFilter(value, filter)
      })
    })

    return result
  })

  // Sort data
  const sortedData = computed(() => {
    if (serverSide) {
      return filteredData.value
    }
    if (!sort.value.column || !sort.value.direction) {
      return filteredData.value
    }

    const { column } = sort.value
    const { direction } = sort.value

    return [...filteredData.value].sort((a, b) => {
      const aVal = a[column as keyof T]
      const bVal = b[column as keyof T]

      if (aVal == null && bVal == null) {
        return 0
      }
      if (aVal == null) {
        return direction === 'asc' ? -1 : 1
      }
      if (bVal == null) {
        return direction === 'asc' ? 1 : -1
      }

      if (typeof aVal === 'string' && typeof bVal === 'string') {
        return direction === 'asc' ? aVal.localeCompare(bVal) : bVal.localeCompare(aVal)
      }

      if (typeof aVal === 'number' && typeof bVal === 'number') {
        return direction === 'asc' ? aVal - bVal : bVal - aVal
      }

      // Check for Date objects using Object.prototype.toString
      if (typeof aVal === 'object' && aVal !== null && typeof bVal === 'object' && bVal !== null) {
        const aToString = Object.prototype.toString.call(aVal)
        const bToString = Object.prototype.toString.call(bVal)
        if (aToString === '[object Date]' && bToString === '[object Date]') {
          const aTime = (aVal as unknown as Date).getTime()
          const bTime = (bVal as unknown as Date).getTime()
          return direction === 'asc' ? aTime - bTime : bTime - aTime
        }
      }

      return 0
    })
  })

  // Processed data (filtered + sorted)
  const processedData = computed(() => sortedData.value)

  // Update pagination total
  watch(
    () => (serverSide ? serverTotal?.value : filteredData.value.length),
    (newTotal: number | undefined) => {
      pagination.value.total = newTotal || 0
      pagination.value.totalPages = Math.ceil((newTotal || 0) / pagination.value.pageSize)

      // Reset to page 1 if current page exceeds total pages
      if (pagination.value.page > pagination.value.totalPages && pagination.value.totalPages > 0) {
        pagination.value.page = 1
      }
    },
    { immediate: true }
  )

  // Paginated data
  const paginatedData = computed(() => {
    if (serverSide) {
      return processedData.value
    }

    const start = (pagination.value.page - 1) * pagination.value.pageSize
    const end = start + pagination.value.pageSize
    return processedData.value.slice(start, end)
  })

  // Selection computed
  const hasSelection = computed(() => selection.value.selected.length > 0)

  // Update selection state
  watch(paginatedData, () => {
    updateSelectionState()
  })

  function updateSelectionState() {
    const currentPageKeys = paginatedData.value.map(getRowKey)
    const selectedKeys = selection.value.selected.map(getRowKey)

    const allSelected =
      currentPageKeys.length > 0 &&
      currentPageKeys.every((key: string | number) => selectedKeys.includes(key))
    const someSelected = currentPageKeys.some((key: string | number) => selectedKeys.includes(key))

    selection.value.selectAll = allSelected
    selection.value.indeterminate = someSelected && !allSelected
  }

  // Filter application logic
  function applyFilter(value: any, filter: FilterCondition): boolean {
    const { operator, value: filterValue, value2 } = filter

    if (value == null) {
      return operator === 'isEmpty'
    }

    switch (operator) {
      case 'equals':
        return value === filterValue
      case 'contains':
        return String(value).toLowerCase().includes(String(filterValue).toLowerCase())
      case 'startsWith':
        return String(value).toLowerCase().startsWith(String(filterValue).toLowerCase())
      case 'endsWith':
        return String(value).toLowerCase().endsWith(String(filterValue).toLowerCase())
      case 'gt':
        return Number(value) > Number(filterValue)
      case 'gte':
        return Number(value) >= Number(filterValue)
      case 'lt':
        return Number(value) < Number(filterValue)
      case 'lte':
        return Number(value) <= Number(filterValue)
      case 'between':
        return Number(value) >= Number(filterValue) && Number(value) <= Number(value2)
      case 'in':
        return Array.isArray(filterValue) && filterValue.includes(value)
      case 'notIn':
        return Array.isArray(filterValue) && !filterValue.includes(value)
      case 'isEmpty':
        return value === '' || value == null
      case 'isNotEmpty':
        return value !== '' && value != null
      default:
        return true
    }
  }

  // Methods
  function setSearch(value: string) {
    search.value = value
    pagination.value.page = 1
  }

  function addFilter(filter: FilterCondition) {
    const index = filters.value.findIndex((f: FilterCondition) => f.column === filter.column)
    if (index >= 0) {
      filters.value[index] = filter
    } else {
      filters.value.push(filter)
    }
    pagination.value.page = 1
  }

  function removeFilter(column: string) {
    filters.value = filters.value.filter((f: FilterCondition) => f.column !== column)
  }

  function clearFilters() {
    filters.value = []
    search.value = ''
    pagination.value.page = 1
  }

  function setSort(column: string, direction?: SortDirection) {
    if (direction !== undefined) {
      sort.value = { column, direction }
    } else {
      // Toggle direction
      if (sort.value.column === column) {
        if (sort.value.direction === 'asc') {
          sort.value.direction = 'desc'
        } else if (sort.value.direction === 'desc') {
          sort.value = { column: null, direction: null }
        } else {
          sort.value.direction = 'asc'
        }
      } else {
        sort.value = { column, direction: 'asc' }
      }
    }
  }

  function clearSort() {
    sort.value = { column: null, direction: null }
  }

  function setPage(page: number) {
    if (page >= 1 && page <= pagination.value.totalPages) {
      pagination.value.page = page
    }
  }

  function setPageSize(size: number) {
    pagination.value.pageSize = size
    pagination.value.page = 1
    pagination.value.totalPages = Math.ceil(pagination.value.total / size)
  }

  function toggleSelect(row: T) {
    const key = getRowKey(row)
    const index = selection.value.selected.findIndex((s: T) => getRowKey(s) === key)

    if (index >= 0) {
      selection.value.selected.splice(index, 1)
    } else {
      selection.value.selected.push(row)
    }

    updateSelectionState()
  }

  function toggleSelectAll() {
    if (selection.value.selectAll) {
      // Deselect all from current page
      const currentPageKeys = paginatedData.value.map(getRowKey)
      selection.value.selected = selection.value.selected.filter(
        (s: T) => !currentPageKeys.includes(getRowKey(s))
      )
    } else {
      // Select all from current page
      const currentPageKeys = paginatedData.value.map(getRowKey)
      const selectedKeys = selection.value.selected.map(getRowKey)

      paginatedData.value.forEach((row: T) => {
        if (!selectedKeys.includes(getRowKey(row))) {
          selection.value.selected.push(row)
        }
      })
    }

    updateSelectionState()
  }

  function clearSelection() {
    selection.value.selected = []
    selection.value.selectAll = false
    selection.value.indeterminate = false
  }

  function toggleColumn(columnId: string) {
    const cols = columnsRef.value as DataTableColumn<T>[]
    const column = cols.find((c) => c.id === columnId)
    if (column) {
      column.visible = column.visible === false
    }
  }

  function exportData(options: ExportOptions) {
    const {
      format,
      columns: exportColumns,
      includeHeaders = true,
      selectedOnly = false,
      filename
    } = options

    const dataToExport = selectedOnly ? selection.value.selected : processedData.value
    const cols = columnsRef.value as DataTableColumn<T>[]
    const columnsToExport = cols.filter(
      (col) => col.visible !== false && (!exportColumns || exportColumns.includes(col.id))
    )

    let content = ''
    let mimeType = ''
    let extension = ''

    switch (format) {
      case 'csv':
        content = exportToCSV(dataToExport, columnsToExport, includeHeaders)
        mimeType = 'text/csv;charset=utf-8;'
        extension = 'csv'
        break
      case 'json':
        content = exportToJSON(dataToExport, columnsToExport)
        mimeType = 'application/json;charset=utf-8;'
        extension = 'json'
        break
      default:
        console.warn(`Export format ${format} not supported`)
        return
    }

    const blob = new Blob([content], { type: mimeType })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${filename || 'export'}.${extension}`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  }

  function exportToCSV(data: T[], columns: DataTableColumn<T>[], includeHeaders: boolean): string {
    const rows: string[] = []

    if (includeHeaders) {
      rows.push(columns.map((col: DataTableColumn<T>) => `"${col.label}"`).join(','))
    }

    data.forEach((row: T) => {
      const values = columns.map((col: DataTableColumn<T>) => {
        let value: T[keyof T] | string = row[col.key as keyof T]
        if (col.exportFormatter) {
          value = col.exportFormatter(value, row)
        }
        if (value == null) {
          return ''
        }
        return `"${String(value).replace(/"/g, '""')}"`
      })
      rows.push(values.join(','))
    })

    return rows.join('\n')
  }

  function exportToJSON(data: T[], columns: DataTableColumn<T>[]): string {
    const exportData = data.map((row: T) => {
      const obj: Record<string, unknown> = {}
      columns.forEach((col: DataTableColumn<T>) => {
        let value: T[keyof T] | string = row[col.key as keyof T]
        if (col.exportFormatter) {
          value = col.exportFormatter(value, row)
        }
        obj[col.key as string] = value
      })
      return obj
    })

    return JSON.stringify(exportData, null, 2)
  }

  async function importData(file: File, options?: ImportOptions): Promise<ImportResult> {
    const result: ImportResult = {
      success: false,
      totalRows: 0,
      importedRows: 0,
      errors: [],
      data: []
    }

    try {
      const text = await file.text()
      let rows: Record<string, any>[] = []

      if (file.name.endsWith('.json')) {
        rows = JSON.parse(text)
      } else if (file.name.endsWith('.csv')) {
        rows = parseCSV(text)
      } else {
        throw new Error(t('datatable.import.unsupportedFormat'))
      }

      result.totalRows = rows.length

      rows.forEach((row, index) => {
        // Validate row
        if (options?.validateRow) {
          const validationResult = options.validateRow(row, index)
          if (validationResult !== true) {
            result.errors.push({
              row: index + 1,
              message:
                typeof validationResult === 'string'
                  ? validationResult
                  : t('datatable.import.invalidRow')
            })
            return
          }
        }

        // Transform row
        let transformedRow = row
        if (options?.transformRow) {
          transformedRow = options.transformRow(row, index)
        }

        result.data.push(transformedRow)
        result.importedRows++
      })

      result.success = result.errors.length === 0
    } catch (error) {
      result.errors.push({
        row: 0,
        message: error instanceof Error ? error.message : t('datatable.import.error')
      })
    }

    return result
  }

  function parseCSV(text: string): Record<string, unknown>[] {
    const lines = text.split('\n').filter((line: string) => line.trim())
    if (lines.length < 2) {
      return []
    }

    const headers = parseCSVLine(lines[0] ?? '')
    const rows: Record<string, unknown>[] = []

    for (let i = 1; i < lines.length; i++) {
      const values = parseCSVLine(lines[i] ?? '')
      const row: Record<string, unknown> = {}
      headers.forEach((header: string, index: number) => {
        row[header] = values[index] || ''
      })
      rows.push(row)
    }

    return rows
  }

  function parseCSVLine(line: string): string[] {
    const result: string[] = []
    let current = ''
    let inQuotes = false

    for (let i = 0; i < line.length; i++) {
      const char = line[i]

      if (char === '"') {
        if (inQuotes && line[i + 1] === '"') {
          current += '"'
          i++
        } else {
          inQuotes = !inQuotes
        }
      } else if (char === ',' && !inQuotes) {
        result.push(current.trim())
        current = ''
      } else {
        current += char
      }
    }

    result.push(current.trim())
    return result
  }

  function refresh() {
    // Trigger reactivity by resetting to same values
    pagination.value = { ...pagination.value }
  }

  return {
    // State
    search: search as Ref<string>,
    filters: filters as Ref<FilterCondition[]>,
    sort: sort as Ref<SortState>,
    pagination: pagination as Ref<PaginationState>,
    selection: selection as Ref<SelectionState<T>>,
    visibleColumns: visibleColumns as ComputedRef<DataTableColumn<T>[]>,
    // Computed
    processedData: processedData as ComputedRef<T[]>,
    paginatedData: paginatedData as ComputedRef<T[]>,
    hasSelection,
    // Methods
    setSearch,
    addFilter,
    removeFilter,
    clearFilters,
    setSort,
    clearSort,
    setPage,
    setPageSize,
    toggleSelect,
    toggleSelectAll,
    clearSelection,
    toggleColumn,
    exportData,
    importData,
    refresh
  }
}
