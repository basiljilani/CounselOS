"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import type { Citation } from "@/types";

/** Renders one [S#] citation as a chip. Clicking opens the source document in a
 *  new tab (authenticated blob download) and shows the snippet + page range. */
export default function CitationChip({ citation }: { citation: Citation }) {
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);

  const pages =
    citation.page_start == null
      ? ""
      : citation.page_start === citation.page_end
        ? `p.${citation.page_start}`
        : `p.${citation.page_start}-${citation.page_end}`;

  async function openSource() {
    try {
      setLoading(true);
      const url = await api.downloadUrl(citation.document_id);
      window.open(url, "_blank", "noopener,noreferrer");
    } catch {
      alert("Could not open source document.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="rounded-md border border-border bg-surface p-3 text-sm">
      <div className="flex items-center justify-between gap-2">
        <button
          onClick={() => setOpen((o) => !o)}
          className="flex items-center gap-2 text-left"
        >
          <span className="rounded bg-accent px-1.5 py-0.5 text-xs font-semibold text-accent-fg">
            {citation.marker}
          </span>
          <span className="font-medium text-fg">{citation.filename}</span>
          {pages && <span className="text-faint">{pages}</span>}
        </button>
        <span className="text-xs text-faint">
          {(citation.score * 100).toFixed(0)}% match
        </span>
      </div>
      {open && (
        <div className="mt-2 space-y-2">
          <p className="text-muted">“{citation.snippet}”</p>
          <button
            onClick={openSource}
            disabled={loading}
            className="rounded-md border border-border px-2 py-1 text-xs text-muted transition hover:text-fg disabled:opacity-50"
          >
            {loading ? "Opening…" : "Open source document"}
          </button>
        </div>
      )}
    </div>
  );
}
