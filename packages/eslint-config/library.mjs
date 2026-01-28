/**
 * ESLint configuration for library packages
 */

import { baseRules, ignorePatterns } from './index.mjs'

export const libraryConfig = [
    {
        files: ['**/*.ts', '**/*.tsx', '**/*.js', '**/*.mjs'],
        rules: baseRules
    },
    {
        files: ['*.config.{js,ts,mjs}'],
        rules: {
            'no-console': 'off'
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
]

export default libraryConfig
