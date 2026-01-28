/**
 * API Response Schemas
 * Zod schemas for standardized API responses
 */

import { z } from 'zod'

/**
 * Generic success response
 */
export const successResponseSchema = z.object({
  success: z.literal(true),
  message: z.string().optional(),
  data: z.any().optional()
})

export type SuccessResponse = z.infer<typeof successResponseSchema>

/**
 * Generic error response
 */
export const errorResponseSchema = z.object({
  success: z.literal(false),
  error: z.string(),
  details: z.record(z.string(), z.any()).optional(),
  status: z.number().optional()
})

export type ErrorResponse = z.infer<typeof errorResponseSchema>

/**
 * Pagination metadata
 */
export const paginationSchema = z.object({
  total: z.number(),
  page: z.number(),
  pageSize: z.number(),
  totalPages: z.number()
})

export type Pagination = z.infer<typeof paginationSchema>

/**
 * Paginated response wrapper
 */
export function paginatedResponseSchema<T extends z.ZodTypeAny>(dataSchema: T) {
  return z.object({
    success: z.literal(true),
    data: z.array(dataSchema),
    pagination: paginationSchema
  })
}

/**
 * API response wrapper (success or error)
 */
export function apiResponseSchema<T extends z.ZodTypeAny>(dataSchema: T) {
  return z.union([
    z.object({
      success: z.literal(true),
      data: dataSchema
    }),
    errorResponseSchema
  ])
}

/**
 * Validation error response
 */
export const validationErrorSchema = z.object({
  success: z.literal(false),
  error: z.string(),
  validation_errors: z.record(z.string(), z.array(z.string()))
})

export type ValidationError = z.infer<typeof validationErrorSchema>

/**
 * Helper to create typed API response
 */
export function createApiResponse<T>(
  success: boolean,
  data?: T,
  error?: string
): SuccessResponse | ErrorResponse {
  if (success) {
    return { success: true, data, message: undefined }
  }
  return { success: false, error: error || 'An error occurred' }
}
