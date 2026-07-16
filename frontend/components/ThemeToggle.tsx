"use client";

import { useTheme } from "@/lib/theme";
import { IconMoon, IconSun } from "@/components/icons";

export default function ThemeToggle({ compact = false }: { compact?: boolean }) {
  const { theme, toggle, mounted } = useTheme();
  const isDark = mounted && theme === "dark";

  return (
    <button
      onClick={toggle}
      aria-label="Toggle theme"
      title={isDark ? "Switch to light" : "Switch to dark"}
      className={`flex items-center gap-2 rounded-md border border-border bg-surface-2 text-muted transition hover:text-fg ${
        compact ? "h-9 w-9 justify-center" : "px-3 py-2 text-sm"
      }`}
    >
      {isDark ? <IconSun /> : <IconMoon />}
      {!compact && <span>{isDark ? "Light" : "Dark"}</span>}
    </button>
  );
}
