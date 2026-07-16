"use client";

import { useTheme } from "@/lib/theme";
import { ACCENT_PALETTES, useAccent } from "@/lib/accent";
import { IconCheck, IconMoon, IconSun } from "@/components/icons";
import SectionCard from "@/components/dashboard/SectionCard";

export default function SettingsPage() {
  const { theme, setTheme, mounted } = useTheme();
  const isDark = mounted && theme === "dark";
  const { accent, setAccent } = useAccent(isDark);

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-fg">Settings</h1>
        <p className="mt-1 text-sm text-muted">
          Personal preferences for how CounselOS looks on this device.
        </p>
      </div>

      <SectionCard title="Appearance" subtitle="Choose light or dark mode">
        <div className="flex gap-3">
          <button
            onClick={() => setTheme("light")}
            className={`flex flex-1 items-center justify-center gap-2 rounded-md border px-4 py-3 text-sm font-medium transition ${
              !isDark
                ? "border-accent bg-accent/10 text-accent"
                : "border-border text-muted hover:text-fg"
            }`}
          >
            <IconSun /> Light
          </button>
          <button
            onClick={() => setTheme("dark")}
            className={`flex flex-1 items-center justify-center gap-2 rounded-md border px-4 py-3 text-sm font-medium transition ${
              isDark
                ? "border-accent bg-accent/10 text-accent"
                : "border-border text-muted hover:text-fg"
            }`}
          >
            <IconMoon /> Dark
          </button>
        </div>
      </SectionCard>

      <SectionCard
        title="Accent color"
        subtitle={
          isDark
            ? "Available in light mode only"
            : "Used across buttons, highlights, and charts"
        }
      >
        <div
          className={`grid grid-cols-4 gap-3 ${
            isDark ? "pointer-events-none opacity-40" : ""
          }`}
        >
          {ACCENT_PALETTES.map((p) => {
            const selected = !isDark && accent === p.id;
            return (
              <button
                key={p.id}
                onClick={() => setAccent(p.id)}
                disabled={isDark}
                aria-pressed={selected}
                className={`flex flex-col items-center gap-2 rounded-md border p-3 transition ${
                  selected
                    ? "border-accent ring-2 ring-accent/25"
                    : "border-border hover:border-faint"
                }`}
              >
                <span
                  className="relative flex h-8 w-8 items-center justify-center rounded-full"
                  style={{ backgroundColor: p.swatch }}
                >
                  {selected && (
                    <IconCheck
                      width={14}
                      height={14}
                      stroke="white"
                      strokeWidth={3}
                    />
                  )}
                </span>
                <span className="text-xs text-muted">{p.name}</span>
              </button>
            );
          })}
        </div>
        {isDark && (
          <p className="mt-3 text-xs text-faint">
            Switch to light mode to customize the accent color. Dark mode uses a
            fixed palette tuned for contrast.
          </p>
        )}
      </SectionCard>
    </div>
  );
}
