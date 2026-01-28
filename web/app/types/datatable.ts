/**
 * DataTable Types and Interfaces
 * Comprehensive type definitions for the reusable DataTable component
 */

// Column definition for the table
export interface DataTableColumn<T = any> {
  id: string;
  key: keyof T | string;
  label: string;
  sortable?: boolean;
  filterable?: boolean;
  visible?: boolean;
  width?: string;
  align?: "left" | "center" | "right";
  // Custom render function for cell content
  render?: (value: any, row: T, index: number) => string;
  // Filter type for advanced filtering
  filterType?: "text" | "select" | "date" | "daterange" | "number" | "boolean";
  // Options for select filter type
  filterOptions?: { label: string; value: any }[];
  // Export formatter
  exportFormatter?: (value: any, row: T) => string;
}

// Sort direction
export type SortDirection = "asc" | "desc" | null;

// Sort state
export interface SortState {
  column: string | null;
  direction: SortDirection;
}

// Filter operator
export type FilterOperator =
  | "equals"
  | "contains"
  | "startsWith"
  | "endsWith"
  | "gt"
  | "gte"
  | "lt"
  | "lte"
  | "between"
  | "in"
  | "notIn"
  | "isEmpty"
  | "isNotEmpty";

// Filter condition
export interface FilterCondition {
  column: string;
  operator: FilterOperator;
  value: any;
  value2?: any; // For 'between' operator
}

// Pagination state
export interface PaginationState {
  page: number;
  pageSize: number;
  total: number;
  totalPages: number;
}

// Selection state
export interface SelectionState<T> {
  selected: T[];
  selectAll: boolean;
  indeterminate: boolean;
}

// Action definition
export interface DataTableAction<T = any> {
  id: string;
  label: string;
  icon?: string;
  color?:
    | "primary"
    | "secondary"
    | "success"
    | "warning"
    | "error"
    | "info"
    | "neutral";
  variant?: "solid" | "outline" | "soft" | "ghost" | "link";
  // Show condition - return false to hide action for specific row
  show?: (row: T) => boolean;
  // Disabled condition
  disabled?: (row: T) => boolean;
  // Click handler
  onClick: (row: T) => void | Promise<void>;
  // Confirmation dialog
  confirm?: {
    title: string;
    description: string;
    confirmLabel?: string;
    cancelLabel?: string;
  };
}

// Bulk action definition
export interface DataTableBulkAction<T = any> {
  id: string;
  label: string;
  icon?: string;
  color?:
    | "primary"
    | "secondary"
    | "success"
    | "warning"
    | "error"
    | "info"
    | "neutral";
  variant?: "solid" | "outline" | "soft" | "ghost" | "link";
  // Minimum selection required
  minSelection?: number;
  // Click handler with selected items
  onClick: (selected: T[]) => void | Promise<void>;
  // Confirmation dialog
  confirm?: {
    title: string;
    description: string;
    confirmLabel?: string;
    cancelLabel?: string;
  };
}

// Export format
export type ExportFormat = "csv" | "json" | "xlsx";

// Export options
export interface ExportOptions {
  filename?: string;
  format: ExportFormat;
  columns?: string[]; // Column ids to export, all if not specified
  includeHeaders?: boolean;
  selectedOnly?: boolean;
}

// Import options
export interface ImportOptions {
  accept?: string[];
  maxSize?: number; // in bytes
  validateRow?: (row: Record<string, any>, index: number) => boolean | string;
  transformRow?: (
    row: Record<string, any>,
    index: number,
  ) => Record<string, any>;
}

// Import result
export interface ImportResult {
  success: boolean;
  totalRows: number;
  importedRows: number;
  errors: { row: number; message: string }[];
  data: Record<string, any>[];
}

// DataTable props
export interface DataTableProps<T = any> {
  // Data
  data: T[];
  columns: DataTableColumn<T>[];
  // Unique key for each row
  rowKey?: keyof T | ((row: T) => string | number);
  // Loading state
  loading?: boolean;
  // Empty state
  emptyText?: string;
  emptyIcon?: string;
  // Features toggle
  searchable?: boolean;
  filterable?: boolean;
  sortable?: boolean;
  selectable?: boolean;
  paginated?: boolean;
  exportable?: boolean;
  importable?: boolean;
  columnsToggle?: boolean;
  // Pagination
  pageSize?: number;
  pageSizeOptions?: number[];
  // Actions
  actions?: DataTableAction<T>[];
  bulkActions?: DataTableBulkAction<T>[];
  // Server-side
  serverSide?: boolean;
  total?: number;
  // Styling
  striped?: boolean;
  hoverable?: boolean;
  bordered?: boolean;
  compact?: boolean;
  stickyHeader?: boolean;
}

// DataTable emits
export interface DataTableEmits<T = any> {
  (e: "update:page", page: number): void;
  (e: "update:pageSize", size: number): void;
  (e: "update:sort", sort: SortState): void;
  (e: "update:filters", filters: FilterCondition[]): void;
  (e: "update:search", search: string): void;
  (e: "update:selected", selected: T[]): void;
  (e: "update:columns", columns: DataTableColumn<T>[]): void;
  (e: "row-click", row: T, index: number): void;
  (e: "row-dblclick", row: T, index: number): void;
  (e: "export", options: ExportOptions): void;
  (e: "import", result: ImportResult): void;
}

// Composable return type
export interface UseDataTableReturn<T> {
  // Reactive state
  search: Ref<string>;
  filters: Ref<FilterCondition[]>;
  sort: Ref<SortState>;
  pagination: Ref<PaginationState>;
  selection: Ref<SelectionState<T>>;
  visibleColumns: Ref<DataTableColumn<T>[]>;
  // Computed
  processedData: ComputedRef<T[]>;
  paginatedData: ComputedRef<T[]>;
  hasSelection: ComputedRef<boolean>;
  // Methods
  setSearch: (value: string) => void;
  addFilter: (filter: FilterCondition) => void;
  removeFilter: (column: string) => void;
  clearFilters: () => void;
  setSort: (column: string, direction?: SortDirection) => void;
  clearSort: () => void;
  setPage: (page: number) => void;
  setPageSize: (size: number) => void;
  toggleSelect: (row: T) => void;
  toggleSelectAll: () => void;
  clearSelection: () => void;
  toggleColumn: (columnId: string) => void;
  exportData: (options: ExportOptions) => void;
  importData: (file: File, options?: ImportOptions) => Promise<ImportResult>;
  refresh: () => void;
}
