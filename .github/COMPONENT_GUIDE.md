# Component Development Guide

## Nuxt UI Components Reference

### Buttons (UButton)

#### Valid Props

```typescript
{
  variant: 'solid' | 'outline' | 'soft' | 'ghost' | 'link'
  color: 'primary' | 'secondary' | 'success' | 'info' | 'warning' | 'error' | 'neutral'
  size: 'xs' | 'sm' | 'md' | 'lg' | 'xl'
  loading: boolean
  disabled: boolean
  icon: string  // e.g., 'i-lucide-plus'
  trailing-icon: string
  block: boolean  // Full width
  padded: boolean
}
```

#### Examples

```vue
<!-- Primary action button -->
<UButton icon="i-lucide-plus" @click="handleCreate">
  Create New
</UButton>

<!-- Loading state -->
<UButton :loading="isSubmitting" type="submit">
  Submit
</UButton>

<!-- Ghost variant for secondary actions -->
<UButton variant="ghost" color="neutral" icon="i-lucide-refresh-cw">
  Refresh
</UButton>

<!-- Link variant -->
<UButton variant="link" to="/dashboard">
  Go to Dashboard
</UButton>
```

### Inputs (UInput)

#### Valid Props

```typescript
{
  type: 'text' | 'email' | 'password' | 'number' | 'tel' | 'url'
  size: 'xs' | 'sm' | 'md' | 'lg' | 'xl'
  disabled: boolean
  required: boolean
  placeholder: string
  icon: string // Leading icon
}
```

#### Styling Input Icons

```vue
<!-- Icon positioning with wrapper div -->
<div class="relative">
  <UIcon
    name="i-lucide-user"
    class="absolute start-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400 pointer-events-none z-10"
  />
  <UInput
    v-model="username"
    placeholder="Username"
    size="xl"
    class="[&>input]:ps-12 [&>input]:pe-4 [&>input]:py-3"
  />
</div>

<!-- With trailing icon (slot) -->
<UInput v-model="password" type="password">
  <template #trailing>
    <UButton
      icon="i-lucide-eye"
      variant="ghost"
      size="sm"
      @click="togglePassword"
    />
  </template>
</UInput>
```

### Modals (UModal)

#### Valid Props

```typescript
{
  prevent-close: boolean
  fullscreen: boolean  // For centered dialog effect
}
```

#### Best Practices

```vue
<UModal v-if="showModal" v-model="showModal" :prevent-close="isLoading" fullscreen>
  <UCard class="max-w-md mx-auto">
    <template #header>
      <div class="flex items-center justify-between">
        <h3 class="text-xl font-bold">Title</h3>
        <UButton
          icon="i-lucide-x"
          variant="ghost"
          size="sm"
          @click="showModal = false"
        />
      </div>
    </template>

    <!-- Content -->
    <form @submit.prevent="handleSubmit">
      <!-- Form fields -->
    </form>
  </UCard>
</UModal>
```

### Cards (UCard)

#### Valid UI Props

```typescript
{
  root: string
  header: string
  body: string
  footer: string
}
```

#### Usage

```vue
<!-- Standard card -->
<UCard>
  <template #header>
    <h2>Card Title</h2>
  </template>
  
  <p>Card content</p>
  
  <template #footer>
    <div class="flex justify-end gap-2">
      <UButton>Action</UButton>
    </div>
  </template>
</UCard>

<!-- Apply classes directly -->
<UCard class="overflow-hidden shadow-lg">
  <!-- Content -->
</UCard>
```

### Badges (UBadge)

#### Valid Props

```typescript
{
  color: 'primary' | 'secondary' | 'success' | 'info' | 'warning' | 'error' | 'neutral'
  variant: 'solid' | 'outline' | 'soft' | 'subtle'
  size: 'xs' | 'sm' | 'md' | 'lg'
  label: string
}
```

#### Examples

```vue
<!-- Status badges -->
<UBadge :color="user.is_active ? 'success' : 'neutral'" variant="soft">
  {{ user.is_active ? 'Active' : 'Inactive' }}
</UBadge>

<!-- Count badge -->
<UBadge :label="String(count)" color="primary" size="xs" />
```

### Toggles (UToggle)

```vue
<UToggle v-model="isEnabled" :disabled="loading" size="lg" />

<!-- With label -->
<div class="flex items-center gap-3">
  <UToggle v-model="isEnabled" />
  <span>{{ isEnabled ? 'Enabled' : 'Disabled' }}</span>
</div>
```

### Dropdowns (UDropdownMenu)

```vue
<UDropdownMenu :items="menuItems">
  <UButton
    variant="ghost"
    trailing-icon="i-lucide-chevron-down"
  >
    Menu
  </UButton>
</UDropdownMenu>

<script setup>
const menuItems = computed(() => [
  [
    {
      label: 'Profile',
      icon: 'i-lucide-user',
      click: () => navigateTo('/profile')
    }
  ],
  [
    {
      label: 'Logout',
      icon: 'i-lucide-log-out',
      click: logout
    }
  ]
])
</script>
```

### Tooltips (UTooltip)

```vue
<UTooltip text="Helpful tooltip text" :popper="{ placement: 'right' }">
  <UButton icon="i-lucide-help-circle" />
</UTooltip>
```

### Avatars (UAvatar)

```vue
<UAvatar :alt="user.name" size="sm" :src="user.avatar" />

<!-- Sizes: xs, sm, md, lg, xl, 2xl, 3xl -->
```

### Icons (UIcon)

```vue
<UIcon name="i-lucide-plus" class="w-5 h-5 text-primary-500" />

<!-- Available icon sets: -->
<!-- - i-lucide-* (Lucide icons) -->
<!-- - i-simple-icons-* (Brand icons) -->
```

## DataTable Component

### Column Definition

```typescript
interface DataTableColumn<T> {
  id: string
  key: keyof T
  label: string
  sortable?: boolean
  filterable?: boolean
  filterType?: 'text' | 'select' | 'boolean' | 'date'
  filterOptions?: Array<{ label: string; value: any }>
  exportFormatter?: (value: any) => string
}
```

### Action Definition

```typescript
interface DataTableAction<T> {
  id: string
  label: string
  icon: string
  color?: string
  onClick: (row: T) => void | Promise<void>
  confirm?: {
    title: string
    description: string
  }
}
```

### Usage Example

```vue
<DataTable
  :data="users"
  :columns="columns"
  :loading="pending"
  :actions="rowActions"
  :bulk-actions="bulkActions"
  row-key="id"
  :empty-text="$t('users.noUsers')"
  empty-icon="i-lucide-users"
  :exportable="true"
  :importable="false"
  :prevent-import-modal="true"
  :page-size="10"
  @row-click="handleRowClick"
  @update:selected="selectedRows = $event"
>
  <!-- Custom column templates -->
  <template #cell-name="{ row }">
    <div class="flex items-center gap-3">
      <UAvatar :alt="row.name" size="sm" />
      <span>{{ row.name }}</span>
    </div>
  </template>
</DataTable>
```

## Form Patterns

### Standard Form Layout

```vue
<form class="space-y-5" @submit.prevent="handleSubmit">
  <div class="space-y-4">
    <!-- Input field -->
    <div class="space-y-2">
      <label class="block text-sm font-medium text-gray-700 dark:text-gray-300">
        Email
        <span class="text-red-500">*</span>
      </label>
      <UInput
        v-model="form.email"
        type="email"
        size="lg"
        :disabled="loading"
        required
      />
      <p v-if="errors.email" class="text-sm text-red-500">
        {{ errors.email }}
      </p>
    </div>

    <!-- Toggle field -->
    <div class="space-y-2">
      <label class="block text-sm font-medium text-gray-700 dark:text-gray-300">
        Status
      </label>
      <div class="flex items-center gap-3 p-3 bg-gray-50 dark:bg-gray-900 rounded-lg">
        <UToggle v-model="form.isActive" size="lg" />
        <span class="text-sm font-medium">
          {{ form.isActive ? 'Active' : 'Inactive' }}
        </span>
      </div>
    </div>
  </div>

  <!-- Form actions -->
  <div class="flex justify-end gap-3 pt-4 border-t border-gray-200 dark:border-gray-800">
    <UButton
      type="button"
      variant="ghost"
      color="neutral"
      @click="handleCancel"
    >
      Cancel
    </UButton>
    <UButton
      type="submit"
      icon="i-lucide-save"
      :loading="loading"
    >
      Save
    </UButton>
  </div>
</form>
```

## Tailwind Utility Classes Reference

### Spacing

```
p-{n}   - padding all sides
px-{n}  - padding horizontal
py-{n}  - padding vertical
pt/pr/pb/pl-{n} - individual sides
m-{n}, mx-{n}, my-{n}, mt/mr/mb/ml-{n} - margins
gap-{n} - flex/grid gap
space-x-{n}, space-y-{n} - space between children
```

### Sizing

```
w-{n}, w-full, w-screen, w-auto
h-{n}, h-full, h-screen, h-auto
max-w-{size} (xs, sm, md, lg, xl, 2xl...)
max-h-{n}, min-h-{n}
```

### Flexbox

```
flex, inline-flex
flex-row, flex-col, flex-row-reverse, flex-col-reverse
justify-start, justify-center, justify-end, justify-between, justify-around
items-start, items-center, items-end, items-stretch
flex-wrap, flex-nowrap
flex-1, flex-auto, flex-initial, flex-none
```

### Grid

```
grid, inline-grid
grid-cols-{n}
grid-rows-{n}
gap-{n}
col-span-{n}, row-span-{n}
```

### Positioning

```
static, fixed, absolute, relative, sticky
top-{n}, right-{n}, bottom-{n}, left-{n}
start-{n}, end-{n} (RTL-aware)
inset-{n} (all sides)
z-{n} (z-index)
```

### Typography

```
text-{size} (xs, sm, base, lg, xl, 2xl...)
font-{weight} (thin, light, normal, medium, semibold, bold...)
text-{align} (left, center, right, justify)
text-{color}-{shade} (gray-900, blue-500...)
dark:text-{color} - dark mode variants
leading-{n} (line-height)
tracking-{n} (letter-spacing)
truncate, line-clamp-{n}
uppercase, lowercase, capitalize
```

### Colors

```
text-{color}-{shade}
bg-{color}-{shade}
border-{color}-{shade}
ring-{color}-{shade}

Common shades: 50, 100, 200...900
dark: prefix for dark mode
```

### Borders & Radius

```
border, border-{n}
border-t/r/b/l, border-x, border-y
border-{color}
rounded, rounded-{size} (none, sm, md, lg, xl, 2xl, full)
rounded-t/r/b/l
```

### Effects

```
shadow, shadow-{size} (sm, md, lg, xl, 2xl)
opacity-{n}
ring, ring-{n}
blur, blur-{size}
transition, transition-{property}
duration-{n}, ease-{type}
```

### Display & Visibility

```
block, inline-block, inline, flex, grid, hidden
overflow-{type} (auto, hidden, scroll, visible)
visible, invisible
```

### Responsive Prefixes

```
sm: - 640px and up
md: - 768px and up
lg: - 1024px and up
xl: - 1280px and up
2xl: - 1536px and up
```

### Dark Mode

```
dark:bg-{color}
dark:text-{color}
dark:border-{color}
```

### RTL Support

```
start-{n} instead of left-{n}
end-{n} instead of right-{n}
ms-{n} instead of ml-{n}
me-{n} instead of mr-{n}
rtl:class-name for RTL-specific styles
```

### Arbitrary Values

```
[&>input]:ps-12 - Target nested input
[&>div]:bg-red-500 - Target nested div
w-[320px] - Custom width
text-[#1da1f2] - Custom color
```

## Common Patterns

### Page Layout

```vue
<template>
  <div>
    <!-- Page Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">
          {{ $t('page.title') }}
        </h1>
        <p class="mt-2 text-gray-600 dark:text-gray-400">
          {{ $t('page.description') }}
        </p>
      </div>

      <UButton icon="i-lucide-plus" @click="handleCreate">
        {{ $t('common.create') }}
      </UButton>
    </div>

    <!-- Page Content -->
    <div>
      <!-- Content here -->
    </div>
  </div>
</template>
```

### Loading States

```vue
<div v-if="pending" class="flex items-center justify-center p-12">
  <UIcon name="i-lucide-loader-2" class="w-8 h-8 animate-spin text-primary-500" />
</div>

<div v-else-if="!data?.length" class="text-center p-12">
  <UIcon name="i-lucide-inbox" class="w-16 h-16 mx-auto text-gray-400 mb-4" />
  <p class="text-gray-600 dark:text-gray-400">{{ $t('common.noData') }}</p>
</div>

<div v-else>
  <!-- Data content -->
</div>
```

### Toast Notifications

```vue
<script setup>
const toast = useToast()

const handleSuccess = () => {
  toast.add({
    title: t('success.title'),
    description: t('success.message'),
    color: 'success'
  })
}

const handleError = (error: any) => {
  toast.add({
    title: t('errors.generic'),
    description: error.data?.detail || t('errors.network'),
    color: 'error'
  })
}
</script>
```
