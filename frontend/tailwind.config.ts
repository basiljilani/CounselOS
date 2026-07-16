import type { Config } from "tailwindcss";

/** Semantic color tokens map to CSS variables (RGB channels) defined in
 *  globals.css, so a single `.dark` class on <html> flips the whole theme.
 *  Components use bg-surface / text-fg / border-border / text-muted etc. */
function token(v: string) {
  return `rgb(var(${v}) / <alpha-value>)`;
}

const config: Config = {
  darkMode: "class",
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: token("--bg"),
        surface: token("--surface"),
        "surface-2": token("--surface-2"),
        border: token("--border"),
        fg: token("--fg"),
        muted: token("--muted"),
        faint: token("--faint"),
        accent: token("--accent"),
        "accent-fg": token("--accent-fg"),
        sidebar: token("--sidebar"),
        // Kept for any legacy references.
        ink: token("--fg"),
      },
      boxShadow: {
        card: "0 1px 2px 0 rgb(0 0 0 / 0.04), 0 1px 3px 0 rgb(0 0 0 / 0.04)",
      },
    },
  },
  plugins: [],
};

export default config;
