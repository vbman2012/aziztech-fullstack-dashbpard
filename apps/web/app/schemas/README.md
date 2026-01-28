# Zod Validation in PDF Services

This project uses [Zod](https://zod.dev/) for runtime type validation and schema definition.

## Overview

Zod provides:

- ✅ **Type-safe validation** - Runtime validation with TypeScript inference
- ✅ **Schema composition** - Build complex schemas from simple ones
- ✅ **Error handling** - Detailed validation errors with custom messages
- ✅ **Form validation** - Seamless integration with form handling

## File Structure

```
app/
├── schemas/           # Zod schemas for data validation
│   ├── auth.ts       # Authentication schemas (login, register, etc.)
│   ├── user.ts       # User-related schemas
│   └── api.ts        # API response schemas
└── utils/
    └── zod.ts        # Zod utilities and helpers
```

## Usage Examples

### Basic Form Validation

```typescript
import { loginSchema } from "~/schemas/auth";
import { safeParseForm } from "~/utils/zod";

const form = reactive({
  username: "",
  password: "",
});

const handleSubmit = () => {
  const result = safeParseForm(loginSchema, form);

  if (!result.success) {
    // Handle validation errors
    console.log(result.errors); // { username: '...', password: '...' }
    return;
  }

  // Form is valid, proceed
  const validData = result.data;
};
```

### Using the Form Composable

```typescript
import { registerSchema } from "~/schemas/auth";
import { useZodForm } from "~/utils/zod";

const form = reactive({
  email: "",
  username: "",
  password: "",
  confirmPassword: "",
  acceptTerms: false,
});

const { errors, validate, validateField, clearFieldError } =
  useZodForm(registerSchema);

// Validate entire form
const handleSubmit = () => {
  const result = validate(form);

  if (!result.success) {
    return; // Errors are automatically updated
  }

  // Form is valid
  submitRegistration(result.data);
};

// Validate single field on blur
const handleBlur = (field: keyof typeof form) => {
  validateField(field, form[field]);
};

// Clear error on input
const handleInput = (field: keyof typeof form) => {
  clearFieldError(field);
};
```

### API Response Validation

```typescript
import { userResponseSchema } from "~/schemas/user";
import { apiResponseSchema } from "~/schemas/api";

// Validate API response
const fetchUser = async (id: number) => {
  const response = await $fetch(`/users/${id}`);

  // Parse and validate response
  const result = apiResponseSchema(userResponseSchema).safeParse(response);

  if (!result.success) {
    console.error("Invalid API response", result.error);
    throw new Error("Invalid data received from server");
  }

  return result.data;
};
```

### Creating Custom Schemas

```typescript
import { z } from "zod";
import { stringSchema } from "~/utils/zod";

// Simple schema
export const documentSchema = z.object({
  title: stringSchema({ min: 3, max: 100 }),
  description: stringSchema({ min: 10, max: 500, required: false }),
  tags: z.array(z.string()).min(1).max(10),
  status: z.enum(["draft", "published", "archived"]),
});

export type Document = z.infer<typeof documentSchema>;
```

### Schema Composition

```typescript
import { z } from "zod";

// Base schema
const baseUserSchema = z.object({
  email: emailSchema,
  username: usernameSchema,
});

// Extended schema
const adminUserSchema = baseUserSchema.extend({
  role: z.enum(["admin", "superuser"]),
  permissions: z.array(z.string()),
});

// Partial schema (all fields optional)
const updateUserSchema = baseUserSchema.partial();

// Pick specific fields
const userPreviewSchema = baseUserSchema.pick({
  username: true,
});
```

## Available Schemas

### Authentication (`~/schemas/auth.ts`)

- `loginSchema` - Login form validation
- `registerSchema` - Registration with password confirmation
- `passwordResetRequestSchema` - Password reset request
- `passwordResetSchema` - Password reset with token
- `changePasswordSchema` - Change password for authenticated users
- `updateProfileSchema` - Update user profile

### User Management (`~/schemas/user.ts`)

- `userResponseSchema` - User data from API
- `userListResponseSchema` - Paginated user list
- `createUserSchema` - Create new user (admin)
- `updateUserSchema` - Update existing user (admin)
- `userQuerySchema` - Filter/sort users

### API Responses (`~/schemas/api.ts`)

- `successResponseSchema` - Standard success response
- `errorResponseSchema` - Standard error response
- `paginatedResponseSchema` - Paginated data wrapper
- `apiResponseSchema` - Union of success/error
- `validationErrorSchema` - Validation error details

## Utility Functions

### `safeParseForm(schema, data)`

Safely parse form data and return errors in a user-friendly format.

```typescript
const result = safeParseForm(loginSchema, form);
if (!result.success) {
  // result.errors: { field: 'error message' }
}
```

### `zodErrorToFieldErrors(error)`

Convert Zod error to flat object of field errors.

```typescript
const fieldErrors = zodErrorToFieldErrors(zodError);
// { 'user.email': 'Invalid email', 'user.age': 'Must be a number' }
```

### `useZodForm(schema)`

Composable for reactive form validation.

Returns:

- `errors` - Reactive error object
- `isValidating` - Validation state
- `validate(data)` - Validate entire form
- `validateField(field, value)` - Validate single field
- `clearErrors()` - Clear all errors
- `clearFieldError(field)` - Clear specific field error

## Best Practices

1. **Define schemas in `~/schemas/`** - Keep validation logic separate from components
2. **Use TypeScript inference** - Let Zod infer types: `type User = z.infer<typeof userSchema>`
3. **Validate early** - Validate at form boundaries (submit, API calls)
4. **Custom error messages** - Provide clear, user-friendly error messages
5. **Reuse schemas** - Compose complex schemas from simple building blocks
6. **Validate API responses** - Always validate data from external sources
7. **Use composables** - Leverage `useZodForm` for reactive validation

## Error Messages

Customize error messages using the second parameter:

```typescript
const schema = z.object({
  email: z.string().email("Please enter a valid email address"),
  age: z.number().min(18, "You must be at least 18 years old"),
});
```

Or use predefined messages from `~/utils/zod.ts`:

```typescript
import { errorMessages } from "~/utils/zod";

const schema = z.object({
  password: z.string().min(8, errorMessages.password.min),
});
```

## Resources

- [Zod Documentation](https://zod.dev/)
- [Zod GitHub](https://github.com/colinhacks/zod)
- [TypeScript Integration](https://zod.dev/?id=type-inference)
