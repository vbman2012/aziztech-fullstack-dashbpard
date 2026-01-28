/**
 * Shared ESLint rules for all packages in the monorepo
 */

export const baseRules = {
    // TypeScript specific rules
    '@typescript-eslint/no-explicit-any': 'warn',
    '@typescript-eslint/no-unused-vars': [
        'error',
        {
            argsIgnorePattern: '^_',
            varsIgnorePattern: '^_',
            caughtErrorsIgnorePattern: '^_'
        }
    ],
    '@typescript-eslint/consistent-type-imports': [
        'error',
        {
            prefer: 'type-imports',
            fixStyle: 'inline-type-imports'
        }
    ],
    '@typescript-eslint/no-non-null-assertion': 'warn',
    '@typescript-eslint/ban-ts-comment': [
        'error',
        {
            'ts-expect-error': 'allow-with-description',
            'ts-ignore': 'allow-with-description',
            'ts-nocheck': 'allow-with-description',
            'minimumDescriptionLength': 3
        }
    ],

    // General code quality
    'no-console': [
        'warn',
        {
            allow: ['warn', 'error']
        }
    ],
    'no-debugger': 'warn',
    'no-alert': 'warn',
    'no-var': 'error',
    'prefer-const': 'error',
    'prefer-arrow-callback': 'error',
    'prefer-template': 'error',
    'object-shorthand': ['error', 'always'],
    'no-duplicate-imports': 'error',
    'no-useless-rename': 'error',
    'eqeqeq': [
        'error',
        'always',
        {
            null: 'ignore'
        }
    ],
    'no-nested-ternary': 'warn',
    'no-unneeded-ternary': 'error',
    'no-else-return': [
        'error',
        {
            allowElseIf: false
        }
    ],
    'no-lonely-if': 'error',
    'prefer-destructuring': [
        'error',
        {
            array: false,
            object: true
        }
    ],

    // Best practices
    'curly': ['error', 'all'],
    'dot-notation': 'error',
    'no-eval': 'error',
    'no-implied-eval': 'error',
    'no-new-func': 'error',
    'no-return-await': 'error',
    'no-throw-literal': 'error',
    'require-await': 'warn',
    'no-param-reassign': [
        'error',
        {
            props: true,
            ignorePropertyModificationsFor: [
                'state',
                'acc',
                'e',
                'ctx',
                'context',
                'req',
                'request',
                'res',
                'response'
            ]
        }
    ],

    // Async/Promise handling
    'no-async-promise-executor': 'error',
    'no-await-in-loop': 'warn',
    'no-promise-executor-return': 'error',
    'prefer-promise-reject-errors': 'error',

    // Security
    'no-script-url': 'error',
    'no-new-wrappers': 'error',

    // Performance
    'no-loop-func': 'error',
    'no-new-object': 'error',
    'no-array-constructor': 'error',

    // Code style consistency
    'comma-dangle': [
        'error',
        {
            arrays: 'never',
            objects: 'never',
            imports: 'never',
            exports: 'never',
            functions: 'never'
        }
    ],
    'quotes': [
        'error',
        'single',
        {
            avoidEscape: true,
            allowTemplateLiterals: true
        }
    ],
    'semi': ['error', 'never'],
    'indent': 'off',
    'space-before-function-paren': 'off',
    'max-statements-per-line': ['error', { max: 1 }]
}

export const vueRules = {
    'vue/multi-word-component-names': 'off',
    'vue/no-v-html': 'warn',
    'vue/require-default-prop': 'error',
    'vue/require-prop-types': 'error',
    'vue/component-name-in-template-casing': [
        'error',
        'PascalCase',
        {
            registeredComponentsOnly: false,
            ignores: []
        }
    ],
    'vue/custom-event-name-casing': ['error', 'camelCase'],
    'vue/no-unused-components': 'warn',
    'vue/no-unused-vars': 'error',
    'vue/no-template-shadow': 'error',
    'vue/no-mutating-props': 'error',
    'vue/v-on-event-hyphenation': ['error', 'always'],
    'vue/attribute-hyphenation': ['error', 'always'],
    'vue/prefer-true-attribute-shorthand': 'error',
    'vue/html-self-closing': [
        'error',
        {
            html: {
                void: 'always',
                normal: 'always',
                component: 'always'
            }
        }
    ],
    'vue/max-attributes-per-line': [
        'error',
        {
            singleline: 3,
            multiline: 1
        }
    ],
    'vue/first-attribute-linebreak': [
        'error',
        {
            singleline: 'ignore',
            multiline: 'below'
        }
    ],
    'vue/no-setup-props-reactivity-loss': 'error',
    'vue/block-order': [
        'error',
        {
            order: ['script', 'template', 'style']
        }
    ]
}

export const ignorePatterns = [
    'dist',
    'node_modules',
    '.nuxt',
    '.output',
    'coverage',
    '*.min.js'
]

export default {
    baseRules,
    vueRules,
    ignorePatterns
}
