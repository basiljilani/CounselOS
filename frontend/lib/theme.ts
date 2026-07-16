"use client";

import { useEffect, useState } from "react";
import { ACCENT_KEY, ACCENT_PALETTES, DEFAULT_ACCENT, applyAccent, getStoredAccent } from "./accent";

export type Theme = "light" | "dark";

const KEY = "counselos_theme";

// Inline script injected before paint so there is no light/dark (or accent)
// flash on load. Built from the same ACCENT_PALETTES data used at runtime so
// the two never drift out of sync.
const PALETTE_MAP: Record<string, string> = Object.fromEntries(
  ACCENT_PALETTES.map((p) => [p.id, p.rgb]),
);

export const THEME_INIT_SCRIPT = `(function(){try{
var t=localStorage.getItem('${KEY}');
var d=t?t==='dark':window.matchMedia('(prefers-color-scheme: dark)').matches;
document.documentElement.classList.toggle('dark',d);
if(!d){
  var palettes=${JSON.stringify(PALETTE_MAP)};
  var a=localStorage.getItem('${ACCENT_KEY}')||'${DEFAULT_ACCENT}';
  var c=palettes[a]||palettes.${DEFAULT_ACCENT};
  document.documentElement.style.setProperty('--accent',c);
  document.documentElement.style.setProperty('--accent-fg','255 255 255');
  document.documentElement.style.setProperty('--chart-primary',c);
}
}catch(e){}})();`;

function apply(theme: Theme) {
  document.documentElement.classList.toggle("dark", theme === "dark");
  try {
    localStorage.setItem(KEY, theme);
  } catch {
    /* ignore */
  }
  // Keep accent vars in sync: clear on dark, restore the saved choice on light.
  applyAccent(getStoredAccent(), theme === "dark");
}

export function useTheme() {
  const [theme, setThemeState] = useState<Theme>("light");
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setThemeState(
      document.documentElement.classList.contains("dark") ? "dark" : "light",
    );
    setMounted(true);
  }, []);

  function setTheme(next: Theme) {
    apply(next);
    setThemeState(next);
  }

  function toggle() {
    setTheme(theme === "dark" ? "light" : "dark");
  }

  return { theme, setTheme, toggle, mounted };
}
