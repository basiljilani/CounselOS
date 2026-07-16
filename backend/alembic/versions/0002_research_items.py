"""research_items — external legal research library (case law + legislation)

Not firm/matter-scoped and not wall-filtered: this is public legal knowledge
(AustLII / NSW Caselaw / NSW Legislation), not client work product.

Revision ID: 0002_research_items
Revises: 0001_initial_schema
Create Date: 2026-07-15
"""
from typing import Sequence, Union

from alembic import op

revision: str = "0002_research_items"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


UPGRADE_SQL = r"""
CREATE TABLE research_items (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title         TEXT NOT NULL,
  citation      TEXT NOT NULL,
  item_type     TEXT NOT NULL,
  court         TEXT,
  jurisdiction  TEXT NOT NULL DEFAULT 'NSW',
  decided_date  DATE,
  source_name   TEXT NOT NULL,
  source_url    TEXT NOT NULL,
  topic         TEXT NOT NULL,
  summary       TEXT NOT NULL,
  tags          JSONB NOT NULL DEFAULT '[]',
  embedding     VECTOR(384) NOT NULL,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_research_items_embedding ON research_items USING hnsw (embedding vector_cosine_ops);
CREATE INDEX idx_research_items_topic ON research_items (topic);
"""

DOWNGRADE_SQL = r"""
DROP TABLE IF EXISTS research_items;
"""


def upgrade() -> None:
    op.execute(UPGRADE_SQL)


def downgrade() -> None:
    op.execute(DOWNGRADE_SQL)
