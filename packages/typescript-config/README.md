# @pdf-services/typescript-config

Shared TypeScript configurations for the pdf-services monorepo.

## Available Configurations

- `base.json` - Base configuration for all packages
- `nuxt.json` - Configuration for Nuxt.js applications
- `library.json` - Configuration for library packages with declaration output

## Usage

In your `tsconfig.json`:

```json
{
  "extends": "@pdf-services/typescript-config/base.json",
  "compilerOptions": {
    // Package-specific overrides
  }
}
```
