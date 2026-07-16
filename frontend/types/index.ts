export type Role = "admin" | "partner" | "associate";

export interface User {
  id: string;
  firm_id: string;
  email: string;
  full_name: string;
  role: Role;
  is_active: boolean;
  created_at: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Matter {
  id: string;
  firm_id: string;
  title: string;
  client_name: string | null;
  matter_type: string | null;
  jurisdiction: string | null;
  status: "open" | "closed";
  is_restricted: boolean;
  opened_at: string | null;
  closed_at: string | null;
  created_at: string;
}

export type DocumentStatus =
  | "pending"
  | "parsing"
  | "chunking"
  | "embedding"
  | "indexed"
  | "failed";

export interface DocumentMetadata {
  summary: string | null;
  doc_type: string | null;
  parties: string[];
  tags: string[];
  suggested_by: string;
  is_verified: boolean;
  verified_by: string | null;
  verified_at: string | null;
}

export interface DocumentItem {
  id: string;
  matter_id: string;
  filename: string;
  mime_type: string;
  file_size: number;
  page_count: number | null;
  status: DocumentStatus;
  error_message: string | null;
  created_at: string;
  indexed_at: string | null;
  doc_metadata?: DocumentMetadata | null;
}

export interface Citation {
  marker: string;
  document_id: string;
  filename: string;
  page_start: number | null;
  page_end: number | null;
  snippet: string;
  score: number;
}

export interface SearchResponse {
  query: string;
  had_answer: boolean;
  answer: string;
  citations: Citation[];
}

export interface DashboardKpis {
  accessible_matters: number;
  restricted_matters: number;
  total_documents: number;
  indexed_documents: number;
  failed_documents: number;
  processing_documents: number;
  total_chunks: number;
  total_searches: number;
  answered_searches: number;
  answer_rate: number; // 0..1
  verified_metadata: number;
  unverified_metadata: number;
  active_users_30d: number;
  firm_active_users: number;
  firm_total_users: number;
}

export interface KnowledgeBaseHealth {
  matters_indexed: number;
  matters_pending: number;
  matters_empty: number;
  documents_indexed: number;
  documents_failed: number;
  documents_processing: number;
  corpus_chunks: number;
}

export interface KnowledgeGap {
  query_text: string;
  count: number;
  last_seen: string;
}

export interface AccessRegisterMember {
  name: string;
  role: Role;
  is_active: boolean;
}

export interface AccessRegisterEntry {
  matter_id: string;
  title: string;
  matter_type: string | null;
  members: AccessRegisterMember[];
}

export interface RetentionItem {
  name: string;
  role: Role;
  documents: number;
  chunks: number;
}

export interface RetentionData {
  departed_users: number;
  at_risk_documents: number;
  at_risk_chunks: number;
  items: RetentionItem[];
}

export interface SearchDailyPoint {
  day: string; // ISO date
  total: number;
  answered: number;
}

export interface RecentSearch {
  query_text: string;
  had_answer: boolean;
  created_at: string;
  citations: number;
  user_name: string;
}

export interface MatterStat {
  id: string;
  title: string;
  is_restricted: boolean;
  matter_type: string | null;
  status: "open" | "closed";
  documents: number;
  indexed: number;
  chunks: number;
}

export interface ActivityItem {
  action: string;
  entity_type: string | null;
  created_at: string;
  user_name: string | null;
  metadata: Record<string, unknown>;
}

export interface ComplianceStats {
  logins_7d: number;
  searches_7d: number;
  doc_views_7d: number;
  doc_uploads_7d: number;
  access_grants_7d: number;
  total_events_7d: number;
}

export interface DashboardData {
  generated_at: string;
  role: Role;
  firm_wide: boolean;
  oversight: boolean;
  user_name: string;
  kpis: DashboardKpis;
  ingestion_by_status: Record<DocumentStatus, number>;
  search_daily: SearchDailyPoint[];
  recent_searches: RecentSearch[];
  matters: MatterStat[];
  activity: ActivityItem[];
  compliance?: ComplianceStats;
  users_by_role?: { admin: number; partner: number; associate: number };
  total_users?: number;
  knowledge_base: KnowledgeBaseHealth;
  knowledge_gaps?: KnowledgeGap[];
  access_register?: AccessRegisterEntry[];
  retention?: RetentionData;
}

// ── Research library ──────────────────────────────────────────────────────
export type ResearchItemType = "case" | "legislation";

export interface ResearchItem {
  id: string;
  title: string;
  citation: string;
  item_type: ResearchItemType;
  court: string | null;
  jurisdiction: string;
  decided_date: string | null;
  source_name: string;
  source_url: string;
  topic: string;
  summary: string;
  tags: string[];
  created_at: string;
}

export interface ResearchSearchResult extends ResearchItem {
  score: number;
}

export interface ResearchTopicCount {
  topic: string;
  count: number;
}

// ── Predictive modelling ──────────────────────────────────────────────────
export interface RelatedMatterHit {
  marker: string;
  matter_id: string;
  matter_title: string;
  matter_type: string | null;
  is_restricted: boolean;
  document_id: string;
  filename: string;
  page_start: number | null;
  page_end: number | null;
  snippet: string;
  score: number;
}

export interface RelatedResearchHit {
  marker: string;
  item_id: string;
  title: string;
  citation: string;
  item_type: ResearchItemType;
  court: string | null;
  source_name: string;
  source_url: string;
  topic: string;
  score: number;
}

export interface PredictiveAnalyzeResponse {
  description: string;
  had_insight: boolean;
  brief: string;
  related_matters: RelatedMatterHit[];
  related_research: RelatedResearchHit[];
}

export interface AuditLogItem {
  id: string;
  firm_id: string;
  user_id: string | null;
  action: string;
  entity_type: string | null;
  entity_id: string | null;
  metadata: Record<string, unknown>;
  created_at: string;
}
