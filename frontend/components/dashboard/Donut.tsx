"use client";

// A single-value donut (SVG). `value` is 0..1. Colors default to theme CSS
// variables so it adapts to light/dark. Used for the grounding rate — the
// share of searches that produced a cited answer vs "no answer".
export default function Donut({
  value,
  centerLabel,
  centerSub,
  color = "rgb(var(--chart-primary))",
  track = "rgb(var(--chart-track))",
}: {
  value: number;
  centerLabel: string;
  centerSub?: string;
  color?: string;
  track?: string;
}) {
  const r = 52;
  const c = 2 * Math.PI * r;
  const filled = Math.max(0, Math.min(1, value)) * c;

  return (
    <div className="relative mx-auto h-40 w-40">
      <svg viewBox="0 0 140 140" className="h-full w-full -rotate-90">
        <circle cx="70" cy="70" r={r} fill="none" stroke={track} strokeWidth="14" />
        <circle
          cx="70"
          cy="70"
          r={r}
          fill="none"
          stroke={color}
          strokeWidth="14"
          strokeLinecap="round"
          strokeDasharray={`${filled} ${c - filled}`}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-2xl font-semibold text-fg">{centerLabel}</span>
        {centerSub && <span className="text-xs text-faint">{centerSub}</span>}
      </div>
    </div>
  );
}
