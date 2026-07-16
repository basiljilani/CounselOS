"use client";

import { useEffect, useState } from "react";
import MatterList from "@/components/MatterList";
import { api } from "@/lib/api";
import type { Matter } from "@/types";

export default function MattersPage() {
  const [matters, setMatters] = useState<Matter[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .get<Matter[]>("/api/matters")
      .then(setMatters)
      .catch(() => setError("Could not load matters"))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-fg">Matters</h1>
        <p className="mt-1 text-sm text-muted">
          Only matters you are permitted to see are listed.
        </p>
      </div>
      {loading ? (
        <p className="text-sm text-muted">Loading…</p>
      ) : error ? (
        <p className="text-sm text-rose-600 dark:text-rose-400">{error}</p>
      ) : (
        <MatterList matters={matters} />
      )}
    </div>
  );
}
