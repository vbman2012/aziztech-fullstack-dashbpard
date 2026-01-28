# i18n Configuration

This directory contains internationalization (i18n) files for the application.

## Supported Languages

- **English (en)**: Default language, LTR
- **Arabic (ar)**: RTL support

## Directory Structure

```
locales/
├── en.json    # English translations
└── ar.json    # Arabic translations
```

## Adding New Languages

1. Create a new JSON file in the `locales` directory (e.g., `fr.json`)
2. Add the locale configuration in `nuxt.config.ts`:

```typescript
{
  code: 'fr',
  name: 'Français',
  iso: 'fr-FR',
  file: 'fr.json',
  dir: 'ltr'
}
```

3. Update `LanguageSwitcher.vue` to include the new language

## Translation Keys

All translation keys follow a hierarchical structure:

- `common.*` - Common UI elements (buttons, labels, etc.)
- `auth.*` - Authentication-related text
- `nav.*` - Navigation items
- `dashboard.*` - Dashboard page content
- `users.*` - User management
- `roles.*` - Roles and permissions
- `settings.*` - Settings page
- `errors.*` - Error messages
- `footer.*` - Footer content
- `hero.*` - Landing page hero section

## Best Practices

1. **Always use translation keys**: Never hardcode text in components
2. **Use interpolation**: For dynamic values, use `{ }` syntax in translations
3. **Keep keys organized**: Follow the existing hierarchical structure
4. **Test both languages**: Ensure UI works properly in both LTR and RTL
5. **Clean data**: Remove unused translation keys regularly

## RTL Support

The application automatically switches text direction based on the selected language:

- English: `dir="ltr"`
- Arabic: `dir="rtl"`

The layout adjusts automatically using Tailwind CSS logical properties (`start`, `end` instead of `left`, `right`).
