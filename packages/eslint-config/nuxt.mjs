/**
 * ESLint configuration for Nuxt applications
 * This file exports a function that wraps the Nuxt ESLint config
 */

import { baseRules, vueRules, ignorePatterns } from './index.mjs'

/**
 * Creates a Nuxt-specific ESLint configuration
 * @param {Function} withNuxt - The withNuxt function from .nuxt/eslint.config.mjs
 * @returns ESLint flat config
 */
export function createNuxtConfig(withNuxt) {
    return withNuxt(
        {
            files: ['**/*.ts', '**/*.tsx', '**/*.vue'],
            rules: {
                ...baseRules,
                ...vueRules
            }
        },
        {
            files: ['*.config.{js,ts,mjs}', '.eslintrc.{js,cjs}'],
            rules: {
                'no-console': 'off',
                '@typescript-eslint/no-var-requires': 'off'
            }
        },
        {
            files: ['**/*.test.{js,ts}', '**/*.spec.{js,ts}'],
            rules: {
                '@typescript-eslint/no-explicit-any': 'off',
                'no-console': 'off'
            }
        },
        {
            ignores: ignorePatterns
        }
    )
}

export default createNuxtConfig
