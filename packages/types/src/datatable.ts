/**
 * DataTable Types and Interfaces
 * Comprehensive type definitions for the reusable DataTable component
 */

// Column definition for the table
export interface DataTableColumn<T = unknown> {
  id: string
  key: keyof T | string
  label: string
  sortable?: boolean
  filterable?: boolean
  visible?: boolean
  width?: string
  align?: 'left' | 'center' | 'right'
  render?: (value: unknown, row: T, index: number) => string
  filterType?: 'text' | 'select' | 'date' | 'daterange' | 'number' | 'boolean'
  filterOptions?: { label: string; value: unknown }[]
  exportFormatter?: (value: unknown, row: T) => string
}

// Sort direction
export type SortDirection = 'asc' | 'desc' | null

// Sort state
export interface SortState {
  column: string | null
  direction: SortDirection
}

// Filter operator
export type FilterOperator =
  | 'equals'
  | 'contains'
  | 'startsWith'
  | 'endsWith'
  | 'gt'
  | 'gte'
  | 'lt'
  | 'lte'
  | 'between'
  | 'in'
  | 'notIn'
  | 'isEmpty'
  | 'isNotEmpty'

// Filter condition
export interface FilterCondition {
  column: string
  operator: FilterOperator
  value: unknown
  value2?: unknown
}

// Pagination state
export interface PaginationState {
  page: number
  pageSize: number
  total: number
  totalPages: number
}

// Selection state
export interface SelectionState<T> {
  selected: T[]
  selectAll: boolean
  indeterminate: boolean
}

// Action definition
export interface DataTableAction<T = unknown> {
  id: string
  label: string
  icon?: string
  color?:
    | 'primary'
    | 'secondary'
    | 'success'
    | 'warning'
    | 'error'
    | 'info'
    | 'neutral'
  variant?: 'solid' | 'outline' | 'soft' | 'ghost' | 'link'
  show?: (row: T) => boolean
  disabled?: (row: T) => boolean
  onClick: (row: T) => void | Promise<void>
  confirm?: {
    title: string
    description: string
    confirmLabel?: string
    cancelLabel?: string
  }
}

// Bulk action definition
export interface DataTableBulkAction<T = unknown> {
  id: string
  label: string
  icon?: string
  color?:
    | 'primary'
    | 'secondary'
    | 'success'
    | 'warning'
    | 'error'
    | 'info'
    | 'neutral'
  variant?: 'solid' | 'outline' | 'soft' | 'ghost' | 'link'
  minSelection?: number
  onClick: (selected: T[]) => void | Promise<void>
  confirm?: {
    title: string
    description: string
    confirmLabel?: string
    cancelLabel?: string
  }
}

// Export format
export type ExportFormat = 'csv' | 'json' | 'xlsx'

// Export options
export interface ExportOptions {
  filename?: string
  format: ExportFormat
  columns?: string[]
  includeHeaders?: boolean
  selectedOnly?: boolean
}

// Import options
export interface ImportOptions {
  accept?: string[]
  maxSize?: number
  validateRow?: (row: Record<string, unknown>, index: number) => boolean | string
  transformRow?: (
    row: Record<string, unknown>,
    index: number
  ) => Record<string, unknown>
}

// Import result
export interface ImportResult {
  success: boolean
  totalRows: number
  importedRows: number
  errors: { row: number; message: string }[]
  data: Record<string, unknown>[]
}

// DataTable props
export interface DataTableProps<T = unknown> {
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
}
