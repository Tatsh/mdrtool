import js from '@eslint/js';
import pluginPerfectionist from 'eslint-plugin-perfectionist';
import pluginReact from 'eslint-plugin-react';
import pluginReactHooks from 'eslint-plugin-react-hooks';
import globals from 'globals';
import { version as reactVersion } from 'react';
import { defineConfig } from 'eslint/config';
import tseslint from 'typescript-eslint';

export default defineConfig(
  { ignores: ['coverage', 'dist'] },
  js.configs.recommended,
  {
    files: ['**/*.{ts,mts,tsx}'],
    languageOptions: { globals: { ...globals.browser, ...globals.node } },
  },
  ...tseslint.configs.strictTypeChecked,
  ...tseslint.configs.stylisticTypeChecked,
  {
    languageOptions: {
      parserOptions: {
        projectService: { allowDefaultProject: ['*.mts'] },
        tsconfigRootDir: import.meta.dirname,
      },
    },
  },
  pluginReact.configs.flat.recommended,
  pluginReact.configs.flat['jsx-runtime'],
  pluginReactHooks.configs.flat['recommended-latest'],
  {
    plugins: { perfectionist: pluginPerfectionist },
    rules: {
      '@typescript-eslint/consistent-type-assertions': [
        'error',
        { assertionStyle: 'as', objectLiteralTypeAssertions: 'allow-as-parameter' },
      ],
      '@typescript-eslint/no-confusing-void-expression': ['error', { ignoreArrowShorthand: true }],
      '@typescript-eslint/no-unused-vars': [
        'error',
        {
          argsIgnorePattern: '^_',
          caughtErrorsIgnorePattern: '^_',
          destructuredArrayIgnorePattern: '^_',
          varsIgnorePattern: '^_',
        },
      ],
      '@typescript-eslint/restrict-template-expressions': ['error', { allowNumber: true }],
      curly: ['error', 'all'],
      'perfectionist/sort-objects': ['error', { ignoreCase: true, type: 'natural' }],
      'react-hooks/exhaustive-deps': 'error',
      'react/jsx-no-useless-fragment': 'error',
      'react/jsx-sort-props': ['error', { ignoreCase: true }],
      'react/no-array-index-key': 'error',
      'react/prop-types': 'off',
      'react/self-closing-comp': 'error',
    },
    // An explicit version: detection calls an API that ESLint 10 removed.
    settings: { react: { version: reactVersion } },
  },
  {
    files: ['**/*.test.{ts,tsx}'],
    rules: {
      '@typescript-eslint/no-non-null-assertion': 'off',
    },
  },
  {
    // The plugins ship loose types. This file is checked without type information.
    files: ['eslint.config.mts'],
    ...tseslint.configs.disableTypeChecked,
  },
  {
    // The service worker is served as is, outside the TypeScript project.
    files: ['public/sw.js'],
    ...tseslint.configs.disableTypeChecked,
    languageOptions: {
      ...tseslint.configs.disableTypeChecked.languageOptions,
      globals: globals.serviceworker,
    },
  },
);
