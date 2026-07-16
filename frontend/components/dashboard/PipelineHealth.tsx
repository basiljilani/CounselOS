"use client";

import type { DocumentStatus } from "@/types";

// Segmented horizontal bar showing where documents sit in the ingestion
// pipeline (pending → parsing → chunking → embedding → indexed / failed).
const ORDER: DocumentStatus[] = [
  "pending",
  "parsing",
  "chunking",
  "embedding",
  "indexed",
  "failed",
];

const COLOR: Record<DocumentStatus, string> = {
  pending: "#cbd5e1",
  parsing: "#fcd34d",
  chunking: "#fbbf24",
  embedding: "#f59e0b",
  indexed: "#10b981",
  failed: "#f43f5e",
};

const LABEL: Record<DocumentStatus, string> = {
  pending: "Pending",
  parsing: "Parsing",
  chunking: "Chunking",
  embedding: "Embedding",
  indexed: "Indexed",
  failed: "Failed",
};

export default function PipelineHealth({
  counts,
}: {
  counts: Record<DocumentStatus, number>;
}) {
  const total = ORDER.reduce((s, k) => s + (counts[k] || 0), 0);
  const active = ORDER.filter((k) => (counts[k] || 0) > 0);

  return (
    <div>
      <div className="flex h-3 w-full overflow-hidden rounded-full bg-surface-2">
        {total === 0 ? (
          <div className="h-full w-full bg-surface-2" />
        ) : (
          active.map((k) => (
            <div
              key={k}
              className="h-full"
              style={{
                width: `${((counts[k] || 0) / total) * 100}%`,
                backgroundColor: COLOR[k],
              }}
              title={`${LABEL[k]}: ${counts[k]}`}
            />
          ))
        )}
      </div>
      <div className="mt-4 grid grid-cols-2 gap-x-6 gap-y-2 sm:grid-cols-3">
        {ORDER.map((k) => (
          <div key={k} className="flex items-center justify-between text-sm">
            <span className="flex items-center gap-2 text-muted">
              <span
                className="inline-block h-2.5 w-2.5 rounded-sm"
                style={{ backgroundColor: COLOR[k] }}
              />
              {LABEL[k]}
            </span>
            <span className="font-medium text-fg">{counts[k] || 0}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
