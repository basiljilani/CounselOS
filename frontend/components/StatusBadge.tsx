import type { DocumentStatus } from "@/types";
import Badge, { type BadgeTone } from "@/components/Badge";

const TONE: Record<DocumentStatus, BadgeTone> = {
  pending: "neutral",
  parsing: "warning",
  chunking: "warning",
  embedding: "warning",
  indexed: "positive",
  failed: "danger",
};

export default function StatusBadge({ status }: { status: DocumentStatus }) {
  return <Badge tone={TONE[status]}>{status}</Badge>;
}
