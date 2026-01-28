/**
 * Authentication Validation Schemas
 * Zod schemas for authentication-related forms and API requests
 */

import { z } from 'zod'
import {
  emailSchema,
  usernameSchema,
  passwordSchema,
  simplePasswordSchema,
  fullNameSchema
} from '~/utils/zod'

/**
 * Login form schema
 */
export const loginSchema = z.object({
  username: z.string().min(1, 'Username or email is required'),
  password: simplePasswordSchema
})

export type LoginFormData = z.infer<typeof loginSchema>

/**
 * Registration form schema
 */
export const registerSchema = z
  .object({
    email: emailSchema,
    username: usernameSchema,
    full_name: fullNameSchema,
    password: passwordSchema,
    confirmPassword: z.string().min(1, 'Please confirm your password'),
    acceptTerms: z.boolean().refine((val) => val === true, {
      message: 'You must accept the terms and conditions'
    })
  })
  .refine((data) => data.password === data.confirmPassword, {
    message: 'Passwords do not match',
    path: ['confirmPassword']
  })

export type RegisterFormData = z.infer<typeof registerSchema>

/**
 * Password reset request schema
 */
export const passwordResetRequestSchema = z.object({
  email: emailSchema
})

export type PasswordResetRequestData = z.infer<typeof passwordResetRequestSchema>

/**
 * Password reset schema
 */
export const passwordResetSchema = z
  .object({
    token: z.string().min(1, 'Reset token is required'),
    password: passwordSchema,
    confirmPassword: z.string().min(1, 'Please confirm your password')
  })
  .refine((data) => data.password === data.confirmPassword, {
    message: 'Passwords do not match',
    path: ['confirmPassword']
  })

export type PasswordResetData = z.infer<typeof passwordResetSchema>

/**
 * Change password schema (for authenticated users)
 */
export const changePasswordSchema = z
  .object({
    currentPassword: simplePasswordSchema,
    newPassword: passwordSchema,
    confirmPassword: z.string().min(1, 'Please confirm your password')
  })
  .refine((data) => data.newPassword === data.confirmPassword, {
    message: 'Passwords do not match',
    path: ['confirmPassword']
  })
  .refine((data) => data.currentPassword !== data.newPassword, {
    message: 'New password must be different from current password',
    path: ['newPassword']
  })

export type ChangePasswordData = z.infer<typeof changePasswordSchema>

/**
 * Update profile schema
 */
export const updateProfileSchema = z.object({
  email: emailSchema.optional(),
  username: usernameSchema.optional(),
  full_name: fullNameSchema
})

export type UpdateProfileData = z.infer<typeof updateProfileSchema>
