"use client";

import type { AccessRegisterEntry } from "@/types";
import { roleTitle } from "@/lib/roles";
import Badge from "@/components/Badge";

// Every ethical-walled matter and WHO can access it — existence and membership
// only (never contents). The governance view of the wall.
export default function AccessRegister({
  entries,
}: {
  entries: AccessRegisterEntry[];
}) {
  if (entries.length === 0) {
    return <p className="text-sm text-faint">No ethical-walled matters.</p>;
  }
  return (
    <div className="space-y-4">
      {entries.map((e) => (
        <div key={e.matter_id} className="rounded-md border border-border bg-surface-2/50 p-3">
          <div className="flex items-center gap-2">
            <Badge tone="danger">walled</Badge>
            <span className="text-sm font-medium text-fg">{e.title}</span>
          </div>
          <div className="mt-2 flex flex-wrap gap-1.5">
            {e.members.map((m, i) => (
              <Badge
                key={i}
                tone={m.is_active ? "neutral" : "danger"}
                className="gap-1"
                title={m.is_active ? undefined : "Departed user still on the access list"}
              >
                {m.name}
                <span className="text-faint">· {roleTitle(m.role)}</span>
                {!m.is_active && <span className="font-semibold">· departed</span>}
              </Badge>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
