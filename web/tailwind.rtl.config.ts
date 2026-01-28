/**
 * Tailwind CSS RTL Support Plugin
 * Adds RTL-aware utilities for spacing, positioning, and text alignment
 */
export default {
  theme: {
    extend: {
      spacing: {
        "safe-start": "var(--safe-area-inset-start)",
        "safe-end": "var(--safe-area-inset-end)",
      },
    },
  },
};
