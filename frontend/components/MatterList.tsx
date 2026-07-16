"use client";

import Link from "next/link";
import Badge from "@/components/Badge";
import type { Matter } from "@/types";

export default function MatterList({ matters }: { matters: Matter[] }) {
  if (matters.length === 0) {
    return (
      <p className="rounded-md border border-border bg-surface p-6 text-sm text-faint">
        You do not have access to any matters yet.
      </p>
    );
  }

  return (
    <div className="grid gap-3">
      {matters.map((m) => (
        <Link
          key={m.id}
          href={`/matters/${m.id}`}
          className="rounded-md border border-border bg-surface p-4 shadow-card transition hover:border-accent/50"
        >
          <div className="flex items-center justify-between">
            <h3 className="font-medium text-fg">{m.title}</h3>
            {m.is_restricted && <Badge tone="danger">Ethical wall</Badge>}
          </div>
          <p className="mt-1 text-sm text-muted">
            {[m.client_name, m.matter_type, m.jurisdiction, m.status]
              .filter(Boolean)
              .join(" · ")}
          </p>
        </Link>
      ))}
    </div>
  );
}
