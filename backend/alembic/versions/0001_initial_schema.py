"""initial schema — full CounselOS DDL (spec §4)

Creates extensions (vector, pgcrypto), enum types, all tables, and the
pgvector HNSW cosine index. Written as raw DDL to match the spec exactly.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-07-14
"""
from typing import Sequence, Union

from alembic import op

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


UPGRADE_SQL = r"""
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pgcrypto;   -- for gen_random_uuid()

-- ── Tenancy root (single firm in MVP, modelled for growth) ─────────────
CREATE TABLE firms (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name        TEXT NOT NULL,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ── Users & roles ─────────────────────────────────────────────────────
CREATE TYPE user_role AS ENUM ('admin','partner','associate');
CREATE TABLE users (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  firm_id       UUID NOT NULL REFERENCES firms(id) ON DELETE CASCADE,
  email         TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  full_name     TEXT NOT NULL,
  role          user_role NOT NULL DEFAULT 'associate',
  is_active     BOOLEAN NOT NULL DEFAULT true,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ── Matters (closed cases) ────────────────────────────────────────────
CREATE TYPE matter_status AS ENUM ('open','closed');
CREATE TABLE matters (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  firm_id       UUID NOT NULL REFERENCES firms(id) ON DELETE CASCADE,
  title         TEXT NOT NULL,
  client_name   TEXT,
  matter_type   TEXT,
  jurisdiction  TEXT,
  status        matter_status NOT NULL DEFAULT 'closed',
  is_restricted BOOLEAN NOT NULL DEFAULT false,
  opened_at     DATE,
  closed_at     DATE,
  created_by    UUID REFERENCES users(id),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ── Ethical-wall allow-list ───────────────────────────────────────────
CREATE TABLE matter_access (
  matter_id  UUID NOT NULL REFERENCES matters(id) ON DELETE CASCADE,
  user_id    UUID NOT NULL REFERENCES users(id)  ON DELETE CASCADE,
  granted_by UUID REFERENCES users(id),
  granted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (matter_id, user_id)
);

-- ── Documents ─────────────────────────────────────────────────────────
CREATE TYPE document_status AS ENUM
  ('pending','parsing','chunking','embedding','indexed','failed');
CREATE TABLE documents (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  firm_id       UUID NOT NULL REFERENCES firms(id)    ON DELETE CASCADE,
  matter_id     UUID NOT NULL REFERENCES matters(id)  ON DELETE CASCADE,
  filename      TEXT NOT NULL,
  storage_path  TEXT NOT NULL,
  mime_type     TEXT NOT NULL,
  file_size     BIGINT NOT NULL,
  page_count    INT,
  status        document_status NOT NULL DEFAULT 'pending',
  error_message TEXT,
  uploaded_by   UUID REFERENCES users(id),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  indexed_at    TIMESTAMPTZ
);

-- ── LLM-suggested, human-VERIFIED metadata ────────────────────────────
CREATE TABLE document_metadata (
  document_id  UUID PRIMARY KEY REFERENCES documents(id) ON DELETE CASCADE,
  summary      TEXT,
  doc_type     TEXT,
  parties      JSONB NOT NULL DEFAULT '[]',
  tags         JSONB NOT NULL DEFAULT '[]',
  suggested_by TEXT  NOT NULL DEFAULT 'llm',
  is_verified  BOOLEAN NOT NULL DEFAULT false,
  verified_by  UUID REFERENCES users(id),
  verified_at  TIMESTAMPTZ
);

-- ── Chunks + embeddings (matter_id/firm_id denormalized for fast, ─────
--    access-filtered ANN search) ──────────────────────────────────────
CREATE TABLE chunks (
  id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  document_id  UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  matter_id    UUID NOT NULL REFERENCES matters(id)   ON DELETE CASCADE,
  firm_id      UUID NOT NULL REFERENCES firms(id)     ON DELETE CASCADE,
  chunk_index  INT  NOT NULL,
  content      TEXT NOT NULL,
  page_start   INT,
  page_end     INT,
  token_count  INT,
  embedding    VECTOR(384) NOT NULL,
  created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_chunks_embedding ON chunks USING hnsw (embedding vector_cosine_ops);
CREATE INDEX idx_chunks_matter    ON chunks (matter_id);
CREATE INDEX idx_chunks_firm      ON chunks (firm_id);

-- ── Search audit (every query + what it retrieved) ────────────────────
CREATE TABLE queries (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  firm_id     UUID NOT NULL REFERENCES firms(id) ON DELETE CASCADE,
  user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  query_text  TEXT NOT NULL,
  answer_text TEXT,
  had_answer  BOOLEAN NOT NULL DEFAULT false,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE query_citations (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  query_id    UUID NOT NULL REFERENCES queries(id)   ON DELETE CASCADE,
  chunk_id    UUID NOT NULL REFERENCES chunks(id)    ON DELETE CASCADE,
  document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  rank        INT NOT NULL,
  score       DOUBLE PRECISION NOT NULL
);

-- ── Compliance audit trail ────────────────────────────────────────────
CREATE TABLE audit_log (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  firm_id     UUID NOT NULL,
  user_id     UUID,
  action      TEXT NOT NULL,
  entity_type TEXT,
  entity_id   UUID,
  metadata    JSONB NOT NULL DEFAULT '{}',
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""

DOWNGRADE_SQL = r"""
DROP TABLE IF EXISTS audit_log;
DROP TABLE IF EXISTS query_citations;
DROP TABLE IF EXISTS queries;
DROP TABLE IF EXISTS chunks;
DROP TABLE IF EXISTS document_metadata;
DROP TABLE IF EXISTS documents;
DROP TABLE IF EXISTS matter_access;
DROP TABLE IF EXISTS matters;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS firms;
DROP TYPE IF EXISTS document_status;
DROP TYPE IF EXISTS matter_status;
DROP TYPE IF EXISTS user_role;
"""


def upgrade() -> None:
    op.execute(UPGRADE_SQL)


def downgrade() -> None:
    op.execute(DOWNGRADE_SQL)
