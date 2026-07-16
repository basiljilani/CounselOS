"use client";

import { useEffect, useState, type ReactNode } from "react";
import Link from "next/link";
import { api, ApiError } from "@/lib/api";
import { pct, topicLabel } from "@/lib/format";
import { IconExternalLink, IconFolder, IconSparkles } from "@/components/icons";
import Badge from "@/components/Badge";
import type { Matter, PredictiveAnalyzeResponse } from "@/types";

const EXAMPLES = [
  "Tenant wants to break a 5-year retail lease early after the landlord sold the building — is there a right to terminate?",
  "Neighbour's garage has encroached roughly half a metre over our client's boundary for at least a decade.",
  "Off-the-plan purchaser received a sunset rescission notice from the developer with only 10 days' notice.",
  "New owner discovers a right of way easement has been fenced off by the servient owner for two years.",
];

export default function PredictiveModellingPage() {
  const [matters, setMatters] = useState<Matter[]>([]);
  const [mattersLoading, setMattersLoading] = useState(true);
  const [description, setDescription] = useState("");
  const [result, setResult] = useState<PredictiveAnalyzeResponse | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .get<Matter[]>("/api/matters")
      .then(setMatters)
      .catch(() => {})
      .finally(() => setMattersLoading(false));
  }, []);

  async function analyze(e: React.FormEvent) {
    e.preventDefault();
    if (!description.trim()) return;
    setAnalyzing(true);
    setError(null);
    setResult(null);
    try {
      const res = await api.post<PredictiveAnalyzeResponse>("/api/predictive/analyze", {
        description,
      });
      setResult(res);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Analysis failed");
    } finally {
      setAnalyzing(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-2.5">
          <span className="text-accent">
            <IconSparkles width={20} height={20} />
          </span>
          <h1 className="text-2xl font-semibold tracking-tight text-fg">
            Predictive Modelling
          </h1>
        </div>
        <p className="mt-1 text-sm text-muted">
          Describe a new or incoming matter and get a grounded brief citing the
          firm's own related matters and relevant legal research — not an
          outcome prediction, an evidence-based starting point.
        </p>
      </div>

      {/* New case intelligence */}
      <div className="rounded-md border border-border bg-surface p-5 shadow-card">
        <h2 className="text-sm font-semibold text-fg">New case intelligence</h2>
        <p className="mt-0.5 text-xs text-faint">
          Only matters you can access and the public research library are used —
          the same ethical wall as Search applies.
        </p>
        <form onSubmit={analyze} className="mt-4 space-y-3">
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={4}
            placeholder="Describe the incoming matter's facts…"
            className="w-full rounded-md border border-border bg-surface px-3 py-2.5 text-sm text-fg placeholder:text-faint focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20"
          />
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="submit"
              disabled={analyzing || !description.trim()}
              className="rounded-md bg-accent px-5 py-2 text-sm font-medium text-accent-fg transition hover:opacity-90 disabled:opacity-50"
            >
              {analyzing ? "Analyzing…" : "Analyze"}
            </button>
            <span className="text-xs text-faint">or try:</span>
            {EXAMPLES.map((ex) => (
              <button
                key={ex}
                type="button"
                onClick={() => setDescription(ex)}
                className="rounded border border-border px-2.5 py-1 text-xs text-muted transition hover:border-accent hover:text-accent"
              >
                {ex.length > 40 ? ex.slice(0, 40) + "…" : ex}
              </button>
            ))}
          </div>
        </form>

        {error && (
          <p className="mt-4 rounded-md border border-rose-500/30 bg-rose-500/5 p-3 text-sm text-rose-600 dark:text-rose-400">
            {error}
          </p>
        )}

        {result && <IntelligenceBrief result={result} />}
      </div>

      {/* Case library */}
      <div>
        <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-faint">
          <IconFolder width={14} height={14} /> Case library
        </h2>
        {mattersLoading ? (
          <p className="text-sm text-muted">Loading…</p>
        ) : matters.length === 0 ? (
          <p className="text-sm text-faint">No accessible matters.</p>
        ) : (
          <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
            {matters.map((m) => (
              <Link
                key={m.id}
                href={`/matters/${m.id}`}
                className="rounded-md border border-border bg-surface p-3 shadow-card transition hover:border-accent/50"
              >
                <div className="flex items-center gap-1.5">
                  <span className="truncate text-sm font-medium text-fg">{m.title}</span>
                  {m.is_restricted && <Badge tone="danger">walled</Badge>}
                </div>
                <p className="mt-0.5 text-xs text-faint">
                  {m.matter_type ? topicLabel(m.matter_type) : "—"}
                </p>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function IntelligenceBrief({ result }: { result: PredictiveAnalyzeResponse }) {
  if (!result.had_insight) {
    return (
      <div className="mt-4 rounded-md border border-amber-500/30 bg-amber-500/5 p-4">
        <p className="text-sm text-amber-700 dark:text-amber-300">{result.brief}</p>
      </div>
    );
  }

  return (
    <div className="mt-5 space-y-4 border-t border-border pt-4">
      <div className="rounded-md border border-border bg-surface-2/50 p-4">
        <p className="whitespace-pre-wrap text-sm leading-relaxed text-fg">
          {highlightMarkers(result.brief)}
        </p>
        <p className="mt-3 text-xs italic text-faint">
          Informational research assistance only — not a prediction, guarantee,
          or legal advice. Verify every citation before relying on it.
        </p>
      </div>

      {result.related_matters.length > 0 && (
        <div>
          <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-faint">
            Firm precedent cited
          </h3>
          <div className="grid gap-2">
            {result.related_matters.map((m) => (
              <div
                key={m.marker}
                className="rounded-md border border-border bg-surface p-3 text-sm"
              >
                <div className="flex items-center gap-2">
                  <span className="rounded bg-accent px-1.5 py-0.5 text-xs font-semibold text-accent-fg">
                    {m.marker}
                  </span>
                  <Link
                    href={`/matters/${m.matter_id}`}
                    className="font-medium text-fg hover:underline"
                  >
                    {m.matter_title}
                  </Link>
                  {m.is_restricted && <Badge tone="danger">walled</Badge>}
                  <span className="ml-auto text-xs text-faint">{pct(m.score)} match</span>
                </div>
                <p className="mt-1.5 text-xs text-muted">"{m.snippet}"</p>
                <p className="mt-1 text-xs text-faint">
                  {m.filename}
                  {m.page_start && (
                    <>
                      {" "}
                      · p.{m.page_start}
                      {m.page_end && m.page_end !== m.page_start ? `-${m.page_end}` : ""}
                    </>
                  )}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {result.related_research.length > 0 && (
        <div>
          <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-faint">
            Legal research cited
          </h3>
          <div className="grid gap-2">
            {result.related_research.map((r) => (
              <div
                key={r.marker}
                className="rounded-md border border-border bg-surface p-3 text-sm"
              >
                <div className="flex items-center gap-2">
                  <span className="rounded bg-surface-2 px-1.5 py-0.5 text-xs font-semibold text-muted">
                    {r.marker}
                  </span>
                  <span className="font-medium text-fg">{r.title}</span>
                  <span className="ml-auto text-xs text-faint">{pct(r.score)} match</span>
                </div>
                <p className="mt-1 text-xs text-faint">
                  {r.citation} {r.court && <>· {r.court}</>}
                </p>
                <a
                  href={r.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="mt-1.5 inline-flex items-center gap-1 text-xs font-medium text-accent hover:underline"
                >
                  View source ({r.source_name}) <IconExternalLink width={11} height={11} />
                </a>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function highlightMarkers(text: string): ReactNode[] {
  const parts = text.split(/(\[[MR]\d+\])/g);
  return parts.map((part, i) => {
    if (/^\[M\d+\]$/.test(part)) {
      return (
        <span
          key={i}
          className="mx-0.5 rounded bg-accent px-1 py-0.5 text-xs font-semibold text-accent-fg"
        >
          {part.slice(1, -1)}
        </span>
      );
    }
    if (/^\[R\d+\]$/.test(part)) {
      return (
        <span
          key={i}
          className="mx-0.5 rounded bg-surface-2 px-1 py-0.5 text-xs font-semibold text-muted"
        >
          {part.slice(1, -1)}
        </span>
      );
    }
    return <span key={i}>{part}</span>;
  });
}
