/**
 * User Validation Schemas
 * Zod schemas for user-related data and API requests
 */

import { z } from 'zod'
import { emailSchema, usernameSchema, fullNameSchema } from '~/utils/zod'

/**
 * User role enum
 */
export const userRoleSchema = z.enum(['user', 'admin', 'superuser'])

export type UserRole = z.infer<typeof userRoleSchema>

/**
 * User base schema
 */
export const userBaseSchema = z.object({
  id: z.string().or(z.number()),
  email: emailSchema,
  username: usernameSchema,
  full_name: fullNameSchema,
  is_active: z.boolean(),
  is_superuser: z.boolean(),
  created_at: z.string().or(z.date()),
  updated_at: z.string().or(z.date()).optional()
})

export type User = z.infer<typeof userBaseSchema>

/**
 * User response schema (from API)
 */
export const userResponseSchema = userBaseSchema.extend({
  id: z.number(),
  created_at: z.string(),
  updated_at: z.string().optional()
})

export type UserResponse = z.infer<typeof userResponseSchema>

/**
 * User list response schema
 */
export const userListResponseSchema = z.object({
  users: z.array(userResponseSchema),
  total: z.number(),
  skip: z.number(),
  limit: z.number()
})

export type UserListResponse = z.infer<typeof userListResponseSchema>

/**
 * Create user schema (admin)
 */
export const createUserSchema = z.object({
  email: emailSchema,
  username: usernameSchema,
  full_name: fullNameSchema,
  password: z.string().min(8, 'Password must be at least 8 characters'),
  is_active: z.boolean().default(true),
  is_superuser: z.boolean().default(false)
})

export type CreateUserData = z.infer<typeof createUserSchema>

/**
 * Update user schema (admin)
 */
export const updateUserSchema = z.object({
  email: emailSchema.optional(),
  username: usernameSchema.optional(),
  full_name: fullNameSchema,
  is_active: z.boolean().optional(),
  is_superuser: z.boolean().optional()
})

export type UpdateUserData = z.infer<typeof updateUserSchema>

/**
 * User filter/query schema
 */
export const userQuerySchema = z.object({
  skip: z.number().min(0).default(0),
  limit: z.number().min(1).max(100).default(10),
  search: z.string().optional(),
  is_active: z.boolean().optional(),
  is_superuser: z.boolean().optional(),
  sort_by: z.enum(['created_at', 'email', 'username']).default('created_at'),
  sort_order: z.enum(['asc', 'desc']).default('desc')
})

export type UserQuery = z.infer<typeof userQuerySchema>
