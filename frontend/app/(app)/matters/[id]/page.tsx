"use client";

import { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import DocumentUpload from "@/components/DocumentUpload";
import StatusBadge from "@/components/StatusBadge";
import Badge from "@/components/Badge";
import { api, ApiError } from "@/lib/api";
import type { DocumentItem, Matter } from "@/types";

const ACTIVE = new Set(["pending", "parsing", "chunking", "embedding"]);

export default function MatterDetailPage() {
  const params = useParams();
  const matterId = params.id as string;

  const [matter, setMatter] = useState<Matter | null>(null);
  const [docs, setDocs] = useState<DocumentItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const loadDocs = useCallback(async () => {
    const list = await api.get<DocumentItem[]>(
      `/api/matters/${matterId}/documents`,
    );
    setDocs(list);
    return list;
  }, [matterId]);

  useEffect(() => {
    Promise.all([api.get<Matter>(`/api/matters/${matterId}`), loadDocs()])
      .then(([m]) => setMatter(m))
      .catch((e) =>
        setError(e instanceof ApiError ? e.message : "Could not load matter"),
      )
      .finally(() => setLoading(false));
  }, [matterId, loadDocs]);

  useEffect(() => {
    if (!docs.some((d) => ACTIVE.has(d.status))) return;
    const t = setInterval(() => {
      loadDocs().catch(() => {});
    }, 2000);
    return () => clearInterval(t);
  }, [docs, loadDocs]);

  if (loading) return <p className="text-sm text-muted">Loading…</p>;
  if (error) return <p className="text-sm text-rose-600 dark:text-rose-400">{error}</p>;
  if (!matter) return null;

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-3">
          <h1 className="text-2xl font-semibold tracking-tight text-fg">
            {matter.title}
          </h1>
          {matter.is_restricted && <Badge tone="danger">Ethical wall</Badge>}
        </div>
        <p className="mt-1 text-sm text-muted">
          {[matter.client_name, matter.matter_type, matter.jurisdiction, matter.status]
            .filter(Boolean)
            .join(" · ")}
        </p>
      </div>

      <DocumentUpload
        matterId={matterId}
        onUploaded={(doc) => setDocs((prev) => [doc, ...prev])}
      />

      <div className="space-y-3">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-faint">
          Documents
        </h2>
        {docs.length === 0 ? (
          <p className="text-sm text-faint">No documents yet.</p>
        ) : (
          docs.map((d) => <DocumentRow key={d.id} doc={d} onChange={loadDocs} />)
        )}
      </div>
    </div>
  );
}

function DocumentRow({
  doc,
  onChange,
}: {
  doc: DocumentItem;
  onChange: () => Promise<unknown>;
}) {
  const [detail, setDetail] = useState<DocumentItem | null>(null);
  const [open, setOpen] = useState(false);

  async function toggle() {
    if (!open && !detail) {
      const d = await api.get<DocumentItem>(`/api/documents/${doc.id}`);
      setDetail(d);
    }
    setOpen((o) => !o);
  }

  const meta = detail?.doc_metadata;

  return (
    <div className="rounded-md border border-border bg-surface p-4 shadow-card">
      <div className="flex items-center justify-between">
        <button onClick={toggle} className="text-left">
          <span className="font-medium text-fg">{doc.filename}</span>
          <span className="ml-2 text-xs text-faint">
            {doc.page_count ? `${doc.page_count}p` : ""}
          </span>
        </button>
        <StatusBadge status={doc.status} />
      </div>
      {doc.status === "failed" && doc.error_message && (
        <p className="mt-2 text-xs text-rose-600 dark:text-rose-400">
          {doc.error_message}
        </p>
      )}
      {open && detail && (
        <div className="mt-3 border-t border-border pt-3">
          <MetadataPanel
            documentId={doc.id}
            meta={meta ?? null}
            onSaved={async () => {
              const d = await api.get<DocumentItem>(`/api/documents/${doc.id}`);
              setDetail(d);
              await onChange();
            }}
          />
        </div>
      )}
    </div>
  );
}

function MetadataPanel({
  documentId,
  meta,
  onSaved,
}: {
  documentId: string;
  meta: DocumentItem["doc_metadata"];
  onSaved: () => Promise<void>;
}) {
  const [summary, setSummary] = useState(meta?.summary ?? "");
  const [docType, setDocType] = useState(meta?.doc_type ?? "");
  const [tags, setTags] = useState((meta?.tags ?? []).join(", "));
  const [parties, setParties] = useState((meta?.parties ?? []).join(", "));
  const [saving, setSaving] = useState(false);

  async function verify() {
    setSaving(true);
    try {
      await api.post(`/api/documents/${documentId}/metadata/verify`, {
        summary: summary || null,
        doc_type: docType || null,
        tags: tags ? tags.split(",").map((t) => t.trim()).filter(Boolean) : [],
        parties: parties
          ? parties.split(",").map((t) => t.trim()).filter(Boolean)
          : [],
      });
      await onSaved();
    } finally {
      setSaving(false);
    }
  }

  const inputCls =
    "mt-1 w-full rounded border border-border bg-surface px-2 py-1 text-fg focus:border-accent focus:outline-none";

  return (
    <div className="space-y-3 text-sm">
      <div className="flex items-center gap-2">
        <span className="font-semibold text-muted">LLM-suggested metadata</span>
        {meta?.is_verified ? (
          <Badge tone="positive">verified</Badge>
        ) : (
          <Badge tone="warning">unverified — lawyer must confirm</Badge>
        )}
      </div>
      <label className="block">
        <span className="text-xs text-faint">Summary</span>
        <textarea
          value={summary}
          onChange={(e) => setSummary(e.target.value)}
          className={inputCls}
          rows={2}
        />
      </label>
      <label className="block">
        <span className="text-xs text-faint">Type</span>
        <input value={docType} onChange={(e) => setDocType(e.target.value)} className={inputCls} />
      </label>
      <label className="block">
        <span className="text-xs text-faint">Parties (comma-separated)</span>
        <input value={parties} onChange={(e) => setParties(e.target.value)} className={inputCls} />
      </label>
      <label className="block">
        <span className="text-xs text-faint">Tags (comma-separated)</span>
        <input value={tags} onChange={(e) => setTags(e.target.value)} className={inputCls} />
      </label>
      <button
        onClick={verify}
        disabled={saving}
        className="rounded-md bg-accent px-3 py-1.5 text-xs font-medium text-accent-fg transition hover:opacity-90 disabled:opacity-50"
      >
        {saving ? "Saving…" : "Verify & save metadata"}
      </button>
    </div>
  );
}
