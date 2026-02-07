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
  totp_enabled: boolean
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

export interface PermissionUpdate {
  name?: string
  description?: string
  resource?: string
  action?: string
}

// ============================================================================
// User Profile Types
// ============================================================================

export interface UserProfile {
  id: number
  user_id: number
  avatar_url: string | null
  bio: string | null
  phone: string | null
  address: string | null
  city: string | null
  country: string | null
  postal_code: string | null
  job_title: string | null
  company: string | null
  website: string | null
  facebook_url: string | null
  linkedin_url: string | null
  twitter_url: string | null
  github_url: string | null
  instagram_url: string | null
  created_at: string
  updated_at: string
  attachments?: UserAttachment[]
}

export interface UserProfileUpdate {
  bio?: string
  phone?: string
  address?: string
  city?: string
  country?: string
  postal_code?: string
  job_title?: string
  company?: string
  website?: string
  avatar_url?: string
  facebook_url?: string
  linkedin_url?: string
  twitter_url?: string
  github_url?: string
  instagram_url?: string
}

export interface UserAttachment {
  id: number
  profile_id: number
  filename: string
  file_path: string
  file_type: string
  file_size: number
  category: string
  description: string | null
  is_public: boolean
  uploaded_at: string
}

export interface UserAttachmentUpdate {
  category?: string
  description?: string
  is_public?: boolean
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

// ============================================================================
// Two-Factor Authentication (2FA/TOTP) Types
// ============================================================================

export interface TOTPSetupResponse {
  secret: string
  provisioning_uri: string
  qr_code: string
  message: string
}

export interface TOTPStatusResponse {
  enabled: boolean
  message: string
}

export interface TOTPVerifyRequest {
  code: string
}

export interface TOTPEnableRequest {
  code: string
}

export interface TOTPDisableRequest {
  password: string
  code: string
}

export interface TOTPRequiredResponse {
  requires_totp: boolean
  message: string
  temp_token: string
}

export interface TOTPLoginVerifyRequest {
  temp_token: string
  code: string
}
