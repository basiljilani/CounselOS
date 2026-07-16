import type { ReactNode } from "react";
import Badge, { type BadgeTone } from "@/components/Badge";

type Tone = BadgeTone;

const ACCENT: Record<Tone, string> = {
  neutral: "text-fg",
  accent: "text-accent",
  positive: "text-emerald-600 dark:text-emerald-400",
  warning: "text-amber-600 dark:text-amber-400",
  danger: "text-rose-600 dark:text-rose-400",
};

export default function KpiCard({
  label,
  value,
  sub,
  hint,
  tone = "neutral",
  icon,
}: {
  label: string;
  value: ReactNode;
  sub?: string;
  hint?: string;
  tone?: Tone;
  icon?: ReactNode;
}) {
  return (
    <div className="theme-transition rounded-md border border-border bg-surface p-5 shadow-card">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium uppercase tracking-wide text-faint">
          {label}
        </span>
        {icon && (
          <span className="text-faint" aria-hidden>
            {icon}
          </span>
        )}
      </div>
      <div className={`mt-3 text-3xl font-semibold tracking-tight ${ACCENT[tone]}`}>
        {value}
      </div>
      <div className="mt-2 flex items-center gap-2">
        {sub && <Badge tone={tone}>{sub}</Badge>}
        {hint && <span className="text-xs text-faint">{hint}</span>}
      </div>
    </div>
  );
}
