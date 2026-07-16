"use client";

import type { ReactNode } from "react";
import type { SearchResponse } from "@/types";
import CitationChip from "./CitationChip";

/** Renders the grounded answer with inline [S#] markers highlighted, plus the
 *  citation chips. When had_answer is false the "no answer" state is shown and
 *  no citations exist — the UI never fabricates sources. */
export default function AnswerCard({ result }: { result: SearchResponse }) {
  if (!result.had_answer) {
    return (
      <div className="rounded-md border border-amber-500/30 bg-amber-500/5 p-5">
        <h3 className="font-semibold text-amber-700 dark:text-amber-300">
          No grounded answer
        </h3>
        <p className="mt-1 text-sm text-amber-700/90 dark:text-amber-200/90">
          {result.answer}
        </p>
        <p className="mt-2 text-xs text-amber-700/70 dark:text-amber-200/60">
          CounselOS only answers from documents in matters you can access. Nothing
          relevant was found, so no answer was generated.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="rounded-md border border-border bg-surface p-5 shadow-card">
        <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-faint">
          Grounded answer
        </h3>
        <p className="whitespace-pre-wrap leading-relaxed text-fg">
          {highlightMarkers(result.answer)}
        </p>
      </div>
      {result.citations.length > 0 && (
        <div>
          <h4 className="mb-2 text-sm font-semibold uppercase tracking-wide text-faint">
            Sources
          </h4>
          <div className="grid gap-2">
            {result.citations.map((c) => (
              <CitationChip key={c.marker} citation={c} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function highlightMarkers(text: string): ReactNode[] {
  const parts = text.split(/(\[S\d+\])/g);
  return parts.map((part, i) =>
    /^\[S\d+\]$/.test(part) ? (
      <span
        key={i}
        className="mx-0.5 rounded bg-accent px-1 py-0.5 text-xs font-semibold text-accent-fg"
      >
        {part.slice(1, -1)}
      </span>
    ) : (
      <span key={i}>{part}</span>
    ),
  );
}
