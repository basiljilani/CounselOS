"use client";

import { useCallback, useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { actionLabel, actionTone, qs } from "@/lib/format";
import { IconClipboardList } from "@/components/icons";
import type { AuditLogItem } from "@/types";

const PAGE_SIZE = 50;

export default function LogsPage() {
  const [logs, setLogs] = useState<AuditLogItem[]>([]);
  const [actions, setActions] = useState<string[]>([]);
  const [actionFilter, setActionFilter] = useState("");
  const [since, setSince] = useState("");
  const [until, setUntil] = useState("");
  const [q, setQ] = useState("");
  const [offset, setOffset] = useState(0);
  const [hasMore, setHasMore] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(
    async (nextOffset: number, append: boolean) => {
      setLoading(true);
      setError(null);
      try {
        const params = qs({
          action: actionFilter,
          since: since ? new Date(since).toISOString() : undefined,
          until: until ? new Date(until + "T23:59:59").toISOString() : undefined,
          q,
          limit: PAGE_SIZE,
          offset: nextOffset,
        });
        const page = await api.get<AuditLogItem[]>(`/api/audit${params}`);
        setLogs((prev) => (append ? [...prev, ...page] : page));
        setHasMore(page.length === PAGE_SIZE);
        setOffset(nextOffset);
      } catch (e) {
        setError(e instanceof ApiError ? e.message : "Could not load logs");
      } finally {
        setLoading(false);
      }
    },
    [actionFilter, since, until, q],
  );

  useEffect(() => {
    api.get<string[]>("/api/audit/actions").then(setActions).catch(() => {});
  }, []);

  useEffect(() => {
    load(0, false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [actionFilter, since, until]);

  function submitSearch(e: React.FormEvent) {
    e.preventDefault();
    load(0, false);
  }

  function resetFilters() {
    setActionFilter("");
    setSince("");
    setUntil("");
    setQ("");
  }

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-2.5">
          <span className="text-accent">
            <IconClipboardList width={20} height={20} />
          </span>
          <h1 className="text-2xl font-semibold tracking-tight text-fg">Logs</h1>
        </div>
        <p className="mt-1 text-sm text-muted">
          The firm's compliance audit trail — every login, search, document
          access, upload, and access grant.
        </p>
      </div>

      <form
        onSubmit={submitSearch}
        className="flex flex-wrap items-end gap-3 rounded-md border border-border bg-surface p-4 shadow-card"
      >
        <div>
          <label className="mb-1 block text-xs font-medium text-faint">Action</label>
          <select
            value={actionFilter}
            onChange={(e) => setActionFilter(e.target.value)}
            className="rounded-md border border-border bg-surface px-3 py-1.5 text-sm text-fg focus:border-accent focus:outline-none"
          >
            <option value="">All actions</option>
            {actions.map((a) => (
              <option key={a} value={a}>
                {actionLabel(a)}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="mb-1 block text-xs font-medium text-faint">From</label>
          <input
            type="date"
            value={since}
            onChange={(e) => setSince(e.target.value)}
            className="rounded-md border border-border bg-surface px-3 py-1.5 text-sm text-fg focus:border-accent focus:outline-none"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs font-medium text-faint">To</label>
          <input
            type="date"
            value={until}
            onChange={(e) => setUntil(e.target.value)}
            className="rounded-md border border-border bg-surface px-3 py-1.5 text-sm text-fg focus:border-accent focus:outline-none"
          />
        </div>
        <div className="flex-1 min-w-[160px]">
          <label className="mb-1 block text-xs font-medium text-faint">Search</label>
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="action or entity…"
            className="w-full rounded-md border border-border bg-surface px-3 py-1.5 text-sm text-fg placeholder:text-faint focus:border-accent focus:outline-none"
          />
        </div>
        <button
          type="submit"
          className="rounded-md bg-accent px-4 py-1.5 text-sm font-medium text-accent-fg transition hover:opacity-90"
        >
          Apply
        </button>
        <button
          type="button"
          onClick={resetFilters}
          className="rounded-md border border-border px-4 py-1.5 text-sm text-muted transition hover:text-fg"
        >
          Reset
        </button>
      </form>

      {error && (
        <p className="rounded-md border border-rose-500/30 bg-rose-500/5 p-3 text-sm text-rose-600 dark:text-rose-400">
          {error}
        </p>
      )}

      <div className="overflow-hidden rounded-md border border-border bg-surface shadow-card">
        <table className="w-full text-sm">
          <thead className="bg-surface-2 text-left text-xs uppercase text-faint">
            <tr>
              <th className="px-4 py-2.5">Time</th>
              <th className="px-4 py-2.5">Action</th>
              <th className="px-4 py-2.5">Entity</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((l) => (
              <tr key={l.id} className="border-t border-border">
                <td className="px-4 py-2.5 text-faint">
                  {new Date(l.created_at).toLocaleString()}
                </td>
                <td className="px-4 py-2.5">
                  <span className="flex items-center gap-2 font-medium text-fg">
                    <span
                      className={`inline-block h-2 w-2 rounded-full ${actionTone(l.action)}`}
                    />
                    {actionLabel(l.action)}
                  </span>
                </td>
                <td className="px-4 py-2.5 text-muted">{l.entity_type ?? "—"}</td>
              </tr>
            ))}
            {logs.length === 0 && !loading && (
              <tr>
                <td colSpan={3} className="px-4 py-8 text-center text-sm text-faint">
                  No log entries match these filters.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <div className="flex justify-center">
        {loading ? (
          <p className="text-sm text-muted">Loading…</p>
        ) : hasMore ? (
          <button
            onClick={() => load(offset + PAGE_SIZE, true)}
            className="rounded-md border border-border px-4 py-2 text-sm text-muted transition hover:text-fg"
          >
            Load more
          </button>
        ) : null}
      </div>
    </div>
  );
}
