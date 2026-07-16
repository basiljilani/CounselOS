"use client";

import { useEffect, useState } from "react";

export type AccentId =
  | "red"
  | "blue"
  | "cornflower"
  | "purple"
  | "pink"
  | "orange"
  | "green"
  | "teal";

export interface AccentPalette {
  id: AccentId;
  name: string;
  /** "R G B" — CSS variable channel format used by --accent / --chart-primary. */
  rgb: string;
  /** Hex, for swatch preview only. */
  swatch: string;
}

// The exact accent colors from Microsoft Outlook / Microsoft 365 (Fluent design
// system). Hex values are Microsoft's own Fluent accent primaries, not eyeballed
// approximations, so the palette matches the desktop Outlook look 1:1. All are
// dark enough to carry white (`--accent-fg`) foreground text.
export const ACCENT_PALETTES: AccentPalette[] = [
  { id: "red", name: "Red", rgb: "209 52 56", swatch: "#D13438" },
  { id: "blue", name: "Office Blue", rgb: "0 120 212", swatch: "#0078D4" },
  { id: "cornflower", name: "Cornflower", rgb: "79 107 237", swatch: "#4F6BED" },
  { id: "purple", name: "Purple", rgb: "135 100 184", swatch: "#8764B8" },
  { id: "pink", name: "Pink", rgb: "227 0 140", swatch: "#E3008C" },
  { id: "orange", name: "Orange", rgb: "202 80 16", swatch: "#CA5010" },
  { id: "green", name: "Green", rgb: "73 130 5", swatch: "#498205" },
  { id: "teal", name: "Teal", rgb: "3 131 135", swatch: "#038387" },
];

export const ACCENT_KEY = "counselos_accent";
export const DEFAULT_ACCENT: AccentId = "red";

export function paletteFor(id: AccentId): AccentPalette {
  return ACCENT_PALETTES.find((p) => p.id === id) ?? ACCENT_PALETTES[0];
}

export function getStoredAccent(): AccentId {
  try {
    const v = localStorage.getItem(ACCENT_KEY);
    return ACCENT_PALETTES.some((p) => p.id === v) ? (v as AccentId) : DEFAULT_ACCENT;
  } catch {
    return DEFAULT_ACCENT;
  }
}

/** Accent customization is light-mode only. In dark mode this clears any
 *  inline override so the fixed dark palette defined in globals.css wins. */
export function applyAccent(id: AccentId, isDark: boolean) {
  const root = document.documentElement;
  if (isDark) {
    root.style.removeProperty("--accent");
    root.style.removeProperty("--accent-fg");
    root.style.removeProperty("--chart-primary");
    return;
  }
  const p = paletteFor(id);
  root.style.setProperty("--accent", p.rgb);
  root.style.setProperty("--accent-fg", "255 255 255");
  root.style.setProperty("--chart-primary", p.rgb);
  try {
    localStorage.setItem(ACCENT_KEY, id);
  } catch {
    /* ignore */
  }
}

export function useAccent(isDark: boolean) {
  const [accent, setAccentState] = useState<AccentId>(DEFAULT_ACCENT);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setAccentState(getStoredAccent());
    setMounted(true);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function setAccent(id: AccentId) {
    setAccentState(id);
    applyAccent(id, isDark);
  }

  return { accent, setAccent, mounted };
}
