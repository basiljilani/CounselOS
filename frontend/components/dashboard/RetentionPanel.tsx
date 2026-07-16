"use client";

import type { RetentionData } from "@/types";
import { roleTitle } from "@/lib/roles";

// The attrition thesis, made visible: documents uploaded by DEPARTED users that
// remain indexed and searchable. Institutional knowledge retained after the
// person leaves — the core value proposition.
export default function RetentionPanel({ data }: { data: RetentionData }) {
  return (
    <div>
      <div className="flex items-end justify-between">
        <div>
          <div className="text-3xl font-semibold text-fg">
            {data.at_risk_documents}
          </div>
          <div className="text-xs text-faint">
            documents from departed staff, still searchable
          </div>
        </div>
        <div className="text-right">
          <div className="text-sm font-medium text-fg">{data.departed_users}</div>
          <div className="text-xs text-faint">departed</div>
        </div>
      </div>

      {data.items.length > 0 ? (
        <ul className="mt-4 space-y-2 border-t border-border pt-3">
          {data.items.map((it, i) => (
            <li key={i} className="flex items-center justify-between text-sm">
              <span className="flex items-center gap-2 text-muted">
                <span className="inline-block h-2 w-2 rounded-full bg-emerald-500" />
                {it.name}
                <span className="text-faint">· {roleTitle(it.role)}</span>
              </span>
              <span className="text-fg">
                {it.documents} docs · {it.chunks} chunks
              </span>
            </li>
          ))}
        </ul>
      ) : (
        <p className="mt-3 text-xs text-faint">No departed staff on record.</p>
      )}

      <p className="mt-3 text-xs text-faint">
        This knowledge stays searchable across the firm after the author leaves —
        no expertise walks out the door.
      </p>
    </div>
  );
}
