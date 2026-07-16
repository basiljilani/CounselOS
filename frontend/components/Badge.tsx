import type { ReactNode } from "react";

export type BadgeTone =
  | "neutral"
  | "accent"
  | "positive"
  | "warning"
  | "danger";

const TONES: Record<BadgeTone, string> = {
  neutral: "bg-surface-2 text-muted",
  accent: "bg-accent/10 text-accent",
  positive: "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400",
  warning: "bg-amber-500/10 text-amber-600 dark:text-amber-400",
  danger: "bg-rose-500/10 text-rose-600 dark:text-rose-400",
};

/**
 * The single tag/label chip used everywhere in the app. A fixed height plus
 * inline-flex centering is what guarantees visual harmony: every badge is the
 * same size and vertically centered against whatever sits next to it (a heading,
 * body text, a table cell), so tags never sit "high" or "low" relative to each
 * other. Use `tone` for color and `uppercase` for eyebrow-style type labels.
 * Pass `className` for layout only (margins, shrink-0, gap) — never size/color.
 */
export default function Badge({
  children,
  tone = "neutral",
  uppercase = false,
  title,
  className = "",
}: {
  children: ReactNode;
  tone?: BadgeTone;
  uppercase?: boolean;
  title?: string;
  className?: string;
}) {
  return (
    <span
      title={title}
      className={`inline-flex h-5 shrink-0 items-center rounded px-2 text-xs font-medium leading-none align-middle ${
        uppercase ? "text-[11px] uppercase tracking-wide" : ""
      } ${TONES[tone]} ${className}`}
    >
      {children}
    </span>
  );
}
