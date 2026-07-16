"use client";

import type { ActivityItem } from "@/types";
import { actionLabel, actionTone, timeAgo } from "@/lib/format";
import Badge from "@/components/Badge";

export default function ActivityTimeline({ items }: { items: ActivityItem[] }) {
  if (items.length === 0) {
    return <p className="text-sm text-faint">No recent activity.</p>;
  }
  return (
    <ol className="relative space-y-4 before:absolute before:left-[5px] before:top-1 before:h-full before:w-px before:bg-border">
      {items.map((a, i) => (
        <li key={i} className="relative flex gap-3 pl-5">
          <span
            className={`absolute left-0 top-1.5 h-2.5 w-2.5 rounded-full ring-2 ring-surface ${actionTone(
              a.action,
            )}`}
          />
          <div className="min-w-0 flex-1">
            <p className="text-sm text-fg">
              <span className="font-medium">{a.user_name ?? "System"}</span>{" "}
              <span className="text-muted">{actionLabel(a.action)}</span>
              {typeof a.metadata?.filename === "string" && (
                <span className="text-faint"> · {a.metadata.filename}</span>
              )}
              {a.action === "search" && a.metadata?.had_answer === false && (
                <Badge tone="warning" className="ml-1">
                  no answer
                </Badge>
              )}
            </p>
            <span className="text-xs text-faint">{timeAgo(a.created_at)}</span>
          </div>
        </li>
      ))}
    </ol>
  );
}
