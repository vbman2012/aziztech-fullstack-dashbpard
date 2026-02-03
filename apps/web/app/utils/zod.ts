/**
 * Zod Utility Functions
 * Provides helper functions and custom validators for form validation
 */

import { z } from 'zod'
import { reactive, ref, readonly } from 'vue'

/**
 * Custom error messages for common validation rules
 */
export const errorMessages = {
  required: 'This field is required',
  email: 'Please enter a valid email address',
  minLength: (min: number) => `Must be at least ${min} characters`,
  maxLength: (max: number) => `Must be no more than ${max} characters`,
  password: {
    min: 'Password must be at least 8 characters',
    uppercase: 'Password must contain at least one uppercase letter',
    lowercase: 'Password must contain at least one lowercase letter',
    number: 'Password must contain at least one number',
    special: 'Password must contain at least one special character'
  },
  username: {
    invalid: 'Username can only contain letters, numbers, and underscores',
    min: 'Username must be at least 3 characters',
    max: 'Username must be no more than 30 characters'
  }
}

/**
 * Email validation schema
 */
export const emailSchema = z
  .string()
  .min(1, errorMessages.required)
  .email(errorMessages.email)
  .toLowerCase()
  .trim()

/**
 * Username validation schema
 */
export const usernameSchema = z
  .string()
  .min(3, errorMessages.username.min)
  .max(30, errorMessages.username.max)
  .regex(/^[a-zA-Z0-9_]+$/, errorMessages.username.invalid)
  .trim()

/**
 * Password validation schema with strength requirements
 */
export const passwordSchema = z
  .string()
  .min(8, errorMessages.password.min)
  .regex(/[A-Z]/, errorMessages.password.uppercase)
  .regex(/[a-z]/, errorMessages.password.lowercase)
  .regex(/[0-9]/, errorMessages.password.number)
  .regex(/[^a-zA-Z0-9]/, errorMessages.password.special)

/**
 * Simple password schema (for login)
 */
export const simplePasswordSchema = z
  .string()
  .min(1, errorMessages.required)
  .min(8, errorMessages.password.min)

/**
 * Full name validation schema
 */
export const fullNameSchema = z
  .string()
  .min(2, errorMessages.minLength(2))
  .max(100, errorMessages.maxLength(100))
  .trim()
  .optional()

/**
 * Generic string schema with min/max
 */
export const stringSchema = (options?: { min?: number, max?: number, required?: boolean }) => {
  let schema = z.string()

  if (options?.required !== false) {
    schema = schema.min(1, errorMessages.required)
  }

  if (options?.min) {
    schema = schema.min(options.min, errorMessages.minLength(options.min))
  }

  if (options?.max) {
    schema = schema.max(options.max, errorMessages.maxLength(options.max))
  }

  return schema.trim()
}

/**
 * Helper function to safely parse form data with Zod
 */
export function safeParseForm<T>(
  schema: z.ZodType<T>,
  data: unknown
): { success: true, data: T } | { success: false, errors: Record<string, string> } {
  const result = schema.safeParse(data)

  if (result.success) {
    return { success: true, data: result.data }
  }

  const errors: Record<string, string> = {}
  result.error.issues.forEach((issue) => {
    const path = issue.path.join('.')
    errors[path] = issue.message
  })

  return { success: false, errors }
}

/**
 * Helper to extract first error message from Zod error
 */
export function getFirstError<T = unknown>(error: z.ZodError<T>): string {
  return error.issues[0]?.message || 'Validation failed'
}

/**
 * Helper to convert Zod error to flat object of field errors
 */
export function zodErrorToFieldErrors<T = unknown>(error: z.ZodError<T>): Record<string, string> {
  const fieldErrors: Record<string, string> = {}

  error.issues.forEach((issue) => {
    const field = issue.path.join('.')
    if (!fieldErrors[field]) {
      fieldErrors[field] = issue.message
    }
  })

  return fieldErrors
}

/**
 * Create a validated composable for form handling
 */
export function useZodForm<T extends z.ZodRawShape>(schema: z.ZodObject<T>) {
  const errors = reactive<Record<string, string>>({})
  const isValidating = ref(false)

  const validate = (data: z.infer<typeof schema>) => {
    isValidating.value = true
    Object.keys(errors).forEach((key) => {
      delete errors[key]
    })

    const result = schema.safeParse(data)

    if (!result.success) {
      Object.assign(errors, zodErrorToFieldErrors(result.error))
      isValidating.value = false
      return { success: false, errors }
    }

    isValidating.value = false
    return { success: true, data: result.data }
  }

  const validateField = (field: keyof z.infer<typeof schema>, value: unknown) => {
    const fieldSchema = schema.shape[field as string] as z.ZodType | undefined
    if (!fieldSchema) {
      return
    }

    const result = fieldSchema.safeParse(value)
    if (!result.success) {
      errors[field as string] = result.error.issues[0]?.message || 'Invalid value'
    } else {
      delete errors[field as string]
    }
  }

  const clearErrors = () => {
    Object.keys(errors).forEach((key) => {
      delete errors[key]
    })
  }

  const clearFieldError = (field: keyof z.infer<typeof schema>) => {
    delete errors[field as string]
  }

  return {
    errors: readonly(errors),
    isValidating: readonly(isValidating),
    validate,
    validateField,
    clearErrors,
    clearFieldError
  }
}
