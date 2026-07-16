"use client";

import type { KnowledgeGap } from "@/types";
import Badge from "@/components/Badge";

// Top recurring firm-wide questions the corpus could NOT answer — the strongest
// "what should we invest in / acquire next" signal for a managing partner.
export default function KnowledgeGaps({ gaps }: { gaps: KnowledgeGap[] }) {
  if (gaps.length === 0) {
    return (
      <p className="text-sm text-faint">
        No unanswered queries — the corpus covered every question asked.
      </p>
    );
  }
  const max = Math.max(...gaps.map((g) => g.count));
  return (
    <ul className="space-y-2.5">
      {gaps.map((g, i) => (
        <li key={i} className="flex items-center gap-3">
          <span className="w-5 shrink-0 text-right text-xs font-semibold text-faint">
            {i + 1}
          </span>
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm text-fg" title={g.query_text}>
              {g.query_text}
            </p>
            <div className="mt-1 h-1.5 w-full overflow-hidden rounded-full bg-surface-2">
              <div
                className="h-full rounded-full bg-amber-500"
                style={{ width: `${(g.count / max) * 100}%` }}
              />
            </div>
          </div>
          <Badge tone="warning">{g.count}×</Badge>
        </li>
      ))}
    </ul>
  );
}
