"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import KpiCard from "@/components/dashboard/KpiCard";
import SectionCard from "@/components/dashboard/SectionCard";
import SearchActivityChart from "@/components/dashboard/SearchActivityChart";
import Donut from "@/components/dashboard/Donut";
import PipelineHealth from "@/components/dashboard/PipelineHealth";
import ActivityTimeline from "@/components/dashboard/ActivityTimeline";
import StatTile from "@/components/dashboard/StatTile";
import KnowledgeGaps from "@/components/dashboard/KnowledgeGaps";
import AccessRegister from "@/components/dashboard/AccessRegister";
import RetentionPanel from "@/components/dashboard/RetentionPanel";
import Badge from "@/components/Badge";
import { api, ApiError } from "@/lib/api";
import { pct, timeAgo } from "@/lib/format";
import { roleScope, roleTagline, roleTitle } from "@/lib/roles";
import type { DashboardData } from "@/types";

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    try {
      const d = await api.get<DashboardData>("/api/dashboard");
      setData(d);
      setError(null);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not load dashboard");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  if (loading) {
    return <p className="text-sm text-muted">Loading dashboard…</p>;
  }
  if (error || !data) {
    return <p className="text-sm text-rose-600 dark:text-rose-400">{error ?? "No data"}</p>;
  }

  const k = data.kpis;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="text-2xl font-semibold tracking-tight text-fg">
              Dashboard
            </h1>
            <Badge tone="accent">{roleTitle(data.role)}</Badge>
          </div>
          <p className="mt-1 text-sm text-muted">
            Welcome back, {data.user_name.split(" ")[0]} — {roleTagline(data.role)}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <span className="hidden text-xs text-faint sm:inline">
            {roleScope(data.role)} · updated {timeAgo(data.generated_at)}
          </span>
          <button
            onClick={load}
            className="rounded-md border border-border bg-surface px-3 py-1.5 text-sm text-muted transition hover:text-fg"
          >
            Refresh
          </button>
        </div>
      </div>

      {/* Partner oversight banner */}
      {data.oversight && (
        <div className="flex items-start gap-3 rounded-md border border-accent/30 bg-accent/5 p-4">
          <span className="mt-0.5 text-accent" aria-hidden>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z" />
            </svg>
          </span>
          <p className="text-sm text-muted">
            <span className="font-medium text-fg">Firm-wide governance oversight.</span>{" "}
            You can see counts and activity for every matter in the firm, including
            ethical-walled ones. Document retrieval via Search remains strictly
            wall-enforced — oversight never exposes walled document content.
          </p>
        </div>
      )}

      {/* KPI row */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard
          label={data.oversight ? "Firm matters" : "Matters"}
          value={k.accessible_matters}
          sub={`${k.restricted_matters} walled`}
          hint={data.oversight ? "across the firm" : "you can access"}
          tone="accent"
        />
        <KpiCard
          label="Documents indexed"
          value={`${k.indexed_documents}/${k.total_documents}`}
          sub={k.failed_documents > 0 ? `${k.failed_documents} failed` : "all healthy"}
          hint={`${k.total_chunks} chunks`}
          tone={k.failed_documents > 0 ? "danger" : "positive"}
        />
        <KpiCard
          label="Grounding rate"
          value={pct(k.answer_rate)}
          sub={`${k.answered_searches}/${k.total_searches} answered`}
          hint="cited answers"
          tone={k.answer_rate >= 0.6 ? "positive" : "warning"}
        />
        <KpiCard
          label="Verification backlog"
          value={k.unverified_metadata}
          sub={k.unverified_metadata > 0 ? "needs review" : "all verified"}
          hint="LLM metadata"
          tone={k.unverified_metadata > 0 ? "warning" : "positive"}
        />
      </div>

      {/* Adoption + knowledge-base health tiles (firm-wide) */}
      {data.firm_wide && (
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          <StatTile
            label="Active users (30d)"
            value={`${k.active_users_30d}/${k.firm_total_users}`}
            sub={`${k.firm_active_users} active accounts`}
          />
          <StatTile
            label="Matters indexed"
            value={`${data.knowledge_base.matters_indexed}/${data.knowledge_base.matters_indexed + data.knowledge_base.matters_pending + data.knowledge_base.matters_empty}`}
            sub={`${data.knowledge_base.matters_pending} still ingesting`}
          />
          <StatTile
            label="Corpus size"
            value={data.knowledge_base.corpus_chunks}
            sub="indexed chunks"
          />
          <StatTile
            label="Failed documents"
            value={data.knowledge_base.documents_failed}
            sub={data.knowledge_base.documents_processing > 0 ? `${data.knowledge_base.documents_processing} processing` : "pipeline clear"}
          />
        </div>
      )}

      {/* Search activity + grounding donut */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        <SectionCard
          title="Search activity"
          subtitle="Daily volume over the last 14 days"
          className="lg:col-span-2"
        >
          <SearchActivityChart data={data.search_daily} />
        </SectionCard>
        <SectionCard title="Grounding rate" subtitle="Answered vs. no-answer">
          <Donut value={k.answer_rate} centerLabel={pct(k.answer_rate)} centerSub="answered" />
          <div className="mt-4 flex justify-center gap-6 text-xs text-muted">
            <span className="flex items-center gap-1.5">
              <span className="inline-block h-2.5 w-2.5 rounded-full" style={{ background: "rgb(var(--chart-primary))" }} />
              {k.answered_searches} answered
            </span>
            <span className="flex items-center gap-1.5">
              <span className="inline-block h-2.5 w-2.5 rounded-full" style={{ background: "rgb(var(--chart-track))" }} />
              {k.total_searches - k.answered_searches} no answer
            </span>
          </div>
        </SectionCard>
      </div>

      {/* Pipeline health + metadata verification */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        <SectionCard
          title="Ingestion pipeline"
          subtitle="Where documents sit right now"
          className="lg:col-span-2"
        >
          <PipelineHealth counts={data.ingestion_by_status} />
        </SectionCard>
        <SectionCard
          title="Metadata verification"
          subtitle="Lawyer must confirm LLM suggestions"
          action={
            <Link href="/matters" className="text-xs font-medium text-muted transition hover:text-fg">
              Review →
            </Link>
          }
        >
          <VerificationPanel verified={k.verified_metadata} unverified={k.unverified_metadata} />
        </SectionCard>
      </div>

      {/* Knowledge gaps + knowledge retention */}
      {(data.knowledge_gaps || data.retention) && (
        <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
          {data.knowledge_gaps && (
            <SectionCard
              title="Knowledge-gap themes"
              subtitle="Top firm-wide questions the corpus could not answer"
              className={data.retention ? "lg:col-span-2" : "lg:col-span-3"}
            >
              <KnowledgeGaps gaps={data.knowledge_gaps} />
            </SectionCard>
          )}
          {data.retention && (
            <SectionCard
              title="Knowledge retention"
              subtitle="Departed staff · content still searchable"
            >
              <RetentionPanel data={data.retention} />
            </SectionCard>
          )}
        </div>
      )}

      {/* Access governance register (Partner oversight) */}
      {data.access_register && (
        <SectionCard
          title="Access governance register"
          subtitle="Every ethical-walled matter and who can access it — membership only, never contents"
        >
          <AccessRegister entries={data.access_register} />
        </SectionCard>
      )}

      {/* Matters + recent searches */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        <SectionCard
          title={data.oversight ? "All firm matters" : "Matters"}
          subtitle="Documents & indexed chunks per matter"
          className="lg:col-span-2"
        >
          <MattersTable matters={data.matters} />
        </SectionCard>
        <SectionCard
          title="Recent searches"
          subtitle={data.firm_wide ? "Across the firm" : "Your queries"}
        >
          <RecentSearches items={data.recent_searches} showUser={data.firm_wide} />
        </SectionCard>
      </div>

      {/* Activity + compliance/team */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        <SectionCard
          title="Activity timeline"
          subtitle={data.firm_wide ? "Recent firm activity" : "Your recent activity"}
          className="lg:col-span-2"
        >
          <ActivityTimeline items={data.activity} />
        </SectionCard>
        <div className="space-y-5">
          {data.compliance && (
            <SectionCard title="Compliance" subtitle="Audited events · last 7 days">
              <dl className="space-y-2.5 text-sm">
                <StatRow label="Sign-ins" value={data.compliance.logins_7d} />
                <StatRow label="Searches" value={data.compliance.searches_7d} />
                <StatRow label="Document views" value={data.compliance.doc_views_7d} />
                <StatRow label="Uploads" value={data.compliance.doc_uploads_7d} />
                <StatRow label="Access grants" value={data.compliance.access_grants_7d} />
                <div className="mt-2 flex items-center justify-between border-t border-border pt-2.5 font-medium">
                  <span className="text-muted">Total events</span>
                  <span className="text-fg">{data.compliance.total_events_7d}</span>
                </div>
              </dl>
            </SectionCard>
          )}
          {data.users_by_role && (
            <SectionCard title="Team" subtitle={`${data.total_users} users`}>
              <dl className="space-y-2.5 text-sm">
                <StatRow label="Partners" value={data.users_by_role.partner} />
                <StatRow label="Associates" value={data.users_by_role.associate} />
                <StatRow label="Admins" value={data.users_by_role.admin} />
              </dl>
            </SectionCard>
          )}
        </div>
      </div>
    </div>
  );
}

function VerificationPanel({
  verified,
  unverified,
}: {
  verified: number;
  unverified: number;
}) {
  const total = verified + unverified;
  const ratio = total ? verified / total : 0;
  return (
    <div>
      <div className="flex items-end justify-between">
        <div>
          <div className="text-3xl font-semibold text-fg">{unverified}</div>
          <div className="text-xs text-faint">documents awaiting verification</div>
        </div>
        <div className="text-right">
          <div className="text-sm font-medium text-emerald-600 dark:text-emerald-400">
            {verified}
          </div>
          <div className="text-xs text-faint">verified</div>
        </div>
      </div>
      <div className="mt-4 h-2 w-full overflow-hidden rounded-full bg-surface-2">
        <div className="h-full rounded-full bg-emerald-500" style={{ width: `${ratio * 100}%` }} />
      </div>
      <p className="mt-2 text-xs text-faint">
        {total === 0
          ? "No documents indexed yet."
          : `${pct(ratio)} of indexed documents have lawyer-verified metadata.`}
      </p>
    </div>
  );
}

function MattersTable({ matters }: { matters: DashboardData["matters"] }) {
  if (matters.length === 0) {
    return <p className="text-sm text-faint">No accessible matters.</p>;
  }
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="text-left text-xs uppercase tracking-wide text-faint">
            <th className="pb-2 font-medium">Matter</th>
            <th className="pb-2 text-center font-medium">Docs</th>
            <th className="pb-2 text-center font-medium">Chunks</th>
            <th className="pb-2" />
          </tr>
        </thead>
        <tbody>
          {matters.map((m) => (
            <tr key={m.id} className="border-t border-border">
              <td className="py-2.5">
                <div className="flex items-center gap-2">
                  <span className="font-medium text-fg">{m.title}</span>
                  {m.is_restricted && <Badge tone="danger">walled</Badge>}
                </div>
                <div className="text-xs text-faint">
                  {[m.matter_type, m.status].filter(Boolean).join(" · ")}
                </div>
              </td>
              <td className="py-2.5 text-center text-muted">
                {m.indexed}/{m.documents}
              </td>
              <td className="py-2.5 text-center text-muted">{m.chunks}</td>
              <td className="py-2.5 text-right">
                <Link
                  href={`/matters/${m.id}`}
                  className="text-xs font-medium text-muted transition hover:text-fg"
                >
                  Open →
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function RecentSearches({
  items,
  showUser,
}: {
  items: DashboardData["recent_searches"];
  showUser: boolean;
}) {
  if (items.length === 0) {
    return <p className="text-sm text-faint">No searches yet.</p>;
  }
  return (
    <ul className="space-y-3">
      {items.map((s, i) => (
        <li key={i} className="flex items-start gap-3">
          <span
            className={`mt-1 inline-block h-2 w-2 shrink-0 rounded-full ${
              s.had_answer ? "bg-emerald-500" : "bg-amber-400"
            }`}
          />
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm text-fg" title={s.query_text}>
              {s.query_text}
            </p>
            <p className="text-xs text-faint">
              {showUser && <>{s.user_name} · </>}
              {s.had_answer ? `${s.citations} cited` : "no answer"} · {timeAgo(s.created_at)}
            </p>
          </div>
        </li>
      ))}
    </ul>
  );
}

function StatRow({ label, value }: { label: string; value: number }) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-muted">{label}</span>
      <span className="font-medium text-fg">{value}</span>
    </div>
  );
}
