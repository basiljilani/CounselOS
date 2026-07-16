// Small presentational helpers for the dashboard.

export function timeAgo(iso: string): string {
  const then = new Date(iso).getTime();
  const secs = Math.max(0, Math.floor((Date.now() - then) / 1000));
  if (secs < 60) return "just now";
  const mins = Math.floor(secs / 60);
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  if (days < 30) return `${days}d ago`;
  return new Date(iso).toLocaleDateString();
}

const ACTION_LABELS: Record<string, string> = {
  login: "signed in",
  search: "ran a search",
  doc_upload: "uploaded a document",
  doc_view: "viewed a document",
  doc_indexed: "indexed a document",
  grant_access: "granted matter access",
  revoke_access: "revoked matter access",
  create_matter: "created a matter",
  create_user: "created a user",
  verify_metadata: "verified metadata",
  deactivate_user: "deactivated a user",
  activate_user: "reactivated a user",
};

export function actionLabel(action: string): string {
  return ACTION_LABELS[action] ?? action.replace(/_/g, " ");
}

const ACTION_TONE: Record<string, string> = {
  login: "bg-slate-300",
  search: "bg-sky-400",
  doc_upload: "bg-violet-400",
  doc_view: "bg-slate-400",
  doc_indexed: "bg-emerald-400",
  grant_access: "bg-amber-400",
  revoke_access: "bg-rose-400",
  create_matter: "bg-indigo-400",
  create_user: "bg-indigo-400",
  verify_metadata: "bg-emerald-400",
  deactivate_user: "bg-rose-400",
  activate_user: "bg-emerald-400",
};

export function actionTone(action: string): string {
  return ACTION_TONE[action] ?? "bg-slate-300";
}

export function pct(n: number): string {
  return `${Math.round(n * 100)}%`;
}

/** Builds a query string from a params object, skipping empty/undefined values. */
export function qs(params: Record<string, string | number | undefined | null>): string {
  const usp = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (v !== undefined && v !== null && v !== "") usp.set(k, String(v));
  }
  const s = usp.toString();
  return s ? `?${s}` : "";
}

const TOPIC_LABELS: Record<string, string> = {
  commercial_lease: "Retail & Commercial Lease",
  strata: "Strata",
  easement: "Easements",
  adverse_possession: "Adverse Possession",
  off_the_plan: "Off-the-Plan / Sunset Clauses",
  boundary_dispute: "Boundary Disputes",
  mortgage_possession: "Mortgagee Possession",
  compulsory_acquisition: "Compulsory Acquisition",
  development: "Development",
  "m&a_dispute": "M&A Dispute",
};

export function topicLabel(topic: string): string {
  return TOPIC_LABELS[topic] ?? topic.replace(/_/g, " ");
}
