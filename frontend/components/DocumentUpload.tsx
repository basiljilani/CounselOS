"use client";

import { useRef, useState } from "react";
import { api, ApiError } from "@/lib/api";
import type { DocumentItem } from "@/types";

export default function DocumentUpload({
  matterId,
  onUploaded,
}: {
  matterId: string;
  onUploaded: (doc: DocumentItem) => void;
}) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleFile(file: File) {
    setError(null);
    setUploading(true);
    try {
      const form = new FormData();
      form.append("file", file);
      const doc = await api.upload<DocumentItem>(
        `/api/matters/${matterId}/documents`,
        form,
      );
      onUploaded(doc);
      if (inputRef.current) inputRef.current.value = "";
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="rounded-md border border-dashed border-border bg-surface p-4">
      <label className="flex flex-col gap-2 text-sm text-muted">
        <span className="font-medium text-fg">Upload a PDF or DOCX</span>
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
          disabled={uploading}
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) handleFile(f);
          }}
          className="text-sm text-muted file:mr-3 file:rounded-md file:border-0 file:bg-accent file:px-3 file:py-1.5 file:text-sm file:font-medium file:text-accent-fg"
        />
      </label>
      {uploading && (
        <p className="mt-2 text-sm text-amber-600 dark:text-amber-400">
          Uploading & queuing ingestion…
        </p>
      )}
      {error && (
        <p className="mt-2 text-sm text-rose-600 dark:text-rose-400">{error}</p>
      )}
    </div>
  );
}
