/**
 * TypeScript types for API responses
 * Generated from FastAPI Pydantic schemas
 */

// Authentication Types
export interface Token {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface RefreshTokenRequest {
  refresh_token: string
}

export interface LoginRequest {
  username: string
  password: string
}

export interface RegisterRequest {
  email: string
  username: string
  password: string
  full_name?: string
}

// User Types
export interface UserResponse {
  id: number
  email: string
  username: string
  full_name: string | null
  is_active: boolean
  is_superuser: boolean
  created_at: string
  updated_at: string
}

export interface UserWithPermissions extends UserResponse {
  roles: RoleResponse[]
  permissions: string[]
}

export interface UserListResponse {
  items: UserResponse[]
  total: number
  page: number
  size: number
  pages: number
}

export interface UserCreate {
  email: string
  username: string
  password: string
  full_name?: string
  is_active?: boolean
  role_ids?: number[]
}

export interface UserUpdate {
  email?: string
  username?: string
  full_name?: string
  is_active?: boolean
  role_ids?: number[]
}

export interface UserUpdateMe {
  email?: string
  username?: string
  full_name?: string
}

// Role Types
export interface RoleResponse {
  id: number
  name: string
  description: string | null
  is_default: boolean
  permissions: PermissionResponse[]
}

export interface RoleListResponse {
  items: RoleResponse[]
  total: number
}

export interface RoleCreate {
  name: string
  description?: string
  is_default?: boolean
  permission_ids?: number[]
}

export interface RoleUpdate {
  name?: string
  description?: string
  is_default?: boolean
  permission_ids?: number[]
}

// Permission Types
export interface PermissionResponse {
  id: number
  name: string
  description: string | null
  resource: string
  action: string
}

export interface PermissionListResponse {
  items: PermissionResponse[]
  total: number
}

export interface PermissionCreate {
  name: string
  resource: string
  action: string
  description?: string
}

// API Error Response
export interface ApiError {
  detail: string
  status?: string
}

// Pagination params
export interface PaginationParams {
  skip?: number
  limit?: number
}
