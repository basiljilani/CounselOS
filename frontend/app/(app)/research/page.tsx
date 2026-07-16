"use client";

import { useCallback, useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { pct, qs, topicLabel } from "@/lib/format";
import { IconBook, IconExternalLink, IconSearch } from "@/components/icons";
import Badge from "@/components/Badge";
import type { ResearchItem, ResearchSearchResult, ResearchTopicCount } from "@/types";

export default function ResearchPage() {
  const [query, setQuery] = useState("");
  const [topic, setTopic] = useState<string>("");
  const [topics, setTopics] = useState<ResearchTopicCount[]>([]);
  const [browseItems, setBrowseItems] = useState<ResearchItem[]>([]);
  const [searchResults, setSearchResults] = useState<ResearchSearchResult[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [searching, setSearching] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadBrowse = useCallback(async (t: string) => {
    const items = await api.get<ResearchItem[]>(`/api/research${qs({ topic: t })}`);
    setBrowseItems(items);
  }, []);

  useEffect(() => {
    Promise.all([
      api.get<ResearchTopicCount[]>("/api/research/topics"),
      loadBrowse(""),
    ])
      .catch(() => setError("Could not load the research library"))
      .finally(() => setLoading(false));
  }, [loadBrowse]);

  useEffect(() => {
    setSearchResults(null);
    loadBrowse(topic).catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [topic]);

  async function runSearch(e: React.FormEvent) {
    e.preventDefault();
    if (!query.trim()) {
      setSearchResults(null);
      return;
    }
    setSearching(true);
    setError(null);
    try {
      const results = await api.get<ResearchSearchResult[]>(
        `/api/research/search${qs({ q: query, topic })}`,
      );
      setSearchResults(results);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Search failed");
    } finally {
      setSearching(false);
    }
  }

  const totalItems = topics.reduce((s, t) => s + t.count, 0);
  const displayed: (ResearchItem | ResearchSearchResult)[] = searchResults ?? browseItems;

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-2.5">
          <span className="text-accent">
            <IconBook width={22} height={22} />
          </span>
          <h1 className="text-2xl font-semibold tracking-tight text-fg">
            Legal Research
          </h1>
        </div>
        <p className="mt-1 text-sm text-muted">
          {totalItems} curated NSW property-law authorities — real case law and
          legislation sourced from AustLII, NSW Caselaw, and NSW Legislation.
        </p>
      </div>

      <form onSubmit={runSearch} className="flex flex-col gap-3 sm:flex-row">
        <div className="relative flex-1">
          <span className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-faint">
            <IconSearch width={16} height={16} />
          </span>
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Describe a fact pattern or legal question… e.g. 'developer wants to rescind an off-the-plan contract past the sunset date'"
            className="w-full rounded-md border border-border bg-surface py-2.5 pl-9 pr-3 text-sm text-fg placeholder:text-faint focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20"
          />
        </div>
        <select
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          className="rounded-md border border-border bg-surface px-3 py-2.5 text-sm text-fg focus:border-accent focus:outline-none"
        >
          <option value="">All topics</option>
          {topics.map((t) => (
            <option key={t.topic} value={t.topic}>
              {topicLabel(t.topic)} ({t.count})
            </option>
          ))}
        </select>
        <button
          type="submit"
          disabled={searching}
          className="rounded-md bg-accent px-5 py-2.5 text-sm font-medium text-accent-fg transition hover:opacity-90 disabled:opacity-50"
        >
          {searching ? "Searching…" : "Search"}
        </button>
        {searchResults && (
          <button
            type="button"
            onClick={() => {
              setQuery("");
              setSearchResults(null);
            }}
            className="rounded-md border border-border px-4 py-2.5 text-sm text-muted transition hover:text-fg"
          >
            Clear
          </button>
        )}
      </form>

      {error && (
        <p className="rounded-md border border-rose-500/30 bg-rose-500/5 p-3 text-sm text-rose-600 dark:text-rose-400">
          {error}
        </p>
      )}

      {loading ? (
        <p className="text-sm text-muted">Loading…</p>
      ) : displayed.length === 0 ? (
        <p className="text-sm text-faint">No research items match.</p>
      ) : (
        <div className="grid gap-3">
          {displayed.map((item) => (
            <ResearchCard key={item.id} item={item} />
          ))}
        </div>
      )}
    </div>
  );
}

function ResearchCard({ item }: { item: ResearchItem | ResearchSearchResult }) {
  const score = "score" in item ? item.score : undefined;
  return (
    <div className="rounded-md border border-border bg-surface p-4 shadow-card">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <Badge tone={item.item_type === "case" ? "accent" : "neutral"} uppercase>
              {item.item_type === "case" ? "Case Law" : "Legislation"}
            </Badge>
            <Badge tone="neutral">{topicLabel(item.topic)}</Badge>
            {score !== undefined && (
              <span className="text-xs font-medium text-faint">
                {pct(score)} match
              </span>
            )}
          </div>
          <h3 className="mt-1.5 text-sm font-semibold text-fg">{item.title}</h3>
          <p className="mt-0.5 text-xs text-muted">
            {item.citation}
            {item.court && <> · {item.court}</>}
            {item.decided_date && <> · {new Date(item.decided_date).toLocaleDateString()}</>}
          </p>
          <p className="mt-2 text-sm leading-relaxed text-muted">{item.summary}</p>
          {item.tags.length > 0 && (
            <div className="mt-2 flex flex-wrap gap-1.5">
              {item.tags.map((t) => (
                <Badge key={t} tone="neutral">
                  {t}
                </Badge>
              ))}
            </div>
          )}
        </div>
      </div>
      <a
        href={item.source_url}
        target="_blank"
        rel="noopener noreferrer"
        className="mt-3 inline-flex items-center gap-1.5 text-xs font-medium text-accent hover:underline"
      >
        View source ({item.source_name}) <IconExternalLink width={12} height={12} />
      </a>
    </div>
  );
}
