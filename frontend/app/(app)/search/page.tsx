"use client";

import { useState } from "react";
import SearchBar from "@/components/SearchBar";
import AnswerCard from "@/components/AnswerCard";
import { api, ApiError } from "@/lib/api";
import type { SearchResponse } from "@/types";

export default function SearchPage() {
  const [result, setResult] = useState<SearchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function runSearch(query: string) {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await api.post<SearchResponse>("/api/search", { query });
      setResult(res);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Search failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-fg">Search</h1>
        <p className="mt-1 text-sm text-muted">
          Answers are built only from documents in matters you can access, and
          every claim is cited.
        </p>
      </div>
      <SearchBar onSearch={runSearch} loading={loading} />
      {error && (
        <p className="rounded-md border border-rose-500/30 bg-rose-500/5 p-3 text-sm text-rose-600 dark:text-rose-400">
          {error}
        </p>
      )}
      {result && <AnswerCard result={result} />}
    </div>
  );
}
