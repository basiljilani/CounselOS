"""Shared test fixtures.

These tests exercise the REAL Postgres (pgvector) via the async engine, so they
require the infra to be up and migrated first:

    make up && make migrate

Embeddings and the LLM are faked (no model download, no API calls) so the tests
are deterministic and offline. Each test builds an isolated firm and deletes it
(cascade) on teardown.
"""
from __future__ import annotations

import uuid

import pytest
import pytest_asyncio

from app.core.security import hash_password
from app.database import AsyncSessionLocal
from app.models import Chunk, Document, Firm, Matter, MatterAccess, User

EMBED_DIM = 384


def onehot(i: int, dim: int = EMBED_DIM) -> list[float]:
    """A unit vector with 1.0 at index i — cosine 1.0 with itself, 0.0 with any
    other onehot. Lets tests control retrieval matches exactly."""
    v = [0.0] * dim
    v[i % dim] = 1.0
    return v


class FakeEmbedder:
    """Deterministic embedder: maps a keyword to a fixed onehot slot."""

    SLOTS = {"lease": 10, "nightingale": 5, "unrelated": 300}

    @property
    def dim(self) -> int:
        return EMBED_DIM

    def _vec(self, text: str) -> list[float]:
        low = text.lower()
        for kw, slot in self.SLOTS.items():
            if kw in low:
                return onehot(slot)
        return onehot(350)  # default orthogonal-ish slot

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vec(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vec(text)


class RecordingLLM:
    """LLM double that records calls; synthesize returns a canned grounded
    answer. Set `.should_not_be_called` to fail loudly if invoked."""

    def __init__(self, answer: str = "Answer grounded in the source [S1].") -> None:
        self.answer = answer
        self.synthesize_calls = 0
        self.should_not_be_called = False

    def synthesize(self, query_text, sources):
        self.synthesize_calls += 1
        if self.should_not_be_called:
            raise AssertionError("LLM.synthesize was called but must NOT have been")
        return self.answer

    def suggest_metadata(self, document_text):
        return {"summary": None, "doc_type": None, "parties": [], "tags": []}


class Seed:
    firm_id: uuid.UUID
    partner_id: uuid.UUID
    associate_id: uuid.UUID
    lease_matter_id: uuid.UUID
    walled_matter_id: uuid.UUID
    lease_doc_id: uuid.UUID
    walled_doc_id: uuid.UUID


@pytest_asyncio.fixture
async def db():
    async with AsyncSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def seed(db) -> Seed:
    s = Seed()
    firm = Firm(name=f"Test Firm {uuid.uuid4().hex[:8]}")
    db.add(firm)
    await db.flush()
    s.firm_id = firm.id

    partner = User(
        firm_id=firm.id, email=f"p_{uuid.uuid4().hex[:8]}@t.legal",
        full_name="P", password_hash=hash_password("x"), role="partner",
    )
    associate = User(
        firm_id=firm.id, email=f"a_{uuid.uuid4().hex[:8]}@t.legal",
        full_name="A", password_hash=hash_password("x"), role="associate",
    )
    db.add_all([partner, associate])
    await db.flush()
    s.partner_id, s.associate_id = partner.id, associate.id

    lease = Matter(
        firm_id=firm.id, title="Lease dispute", status="closed", is_restricted=False,
    )
    walled = Matter(
        firm_id=firm.id, title="Nightingale", status="closed", is_restricted=True,
    )
    db.add_all([lease, walled])
    await db.flush()
    s.lease_matter_id, s.walled_matter_id = lease.id, walled.id

    # Associate granted lease only; partner granted both.
    db.add_all([
        MatterAccess(matter_id=lease.id, user_id=associate.id, granted_by=partner.id),
        MatterAccess(matter_id=lease.id, user_id=partner.id, granted_by=partner.id),
        MatterAccess(matter_id=walled.id, user_id=partner.id, granted_by=partner.id),
    ])

    lease_doc = Document(
        firm_id=firm.id, matter_id=lease.id, filename="lease.pdf",
        storage_path="x/lease.pdf", mime_type="application/pdf",
        file_size=1, page_count=1, status="indexed",
    )
    walled_doc = Document(
        firm_id=firm.id, matter_id=walled.id, filename="nightingale.pdf",
        storage_path="x/night.pdf", mime_type="application/pdf",
        file_size=1, page_count=1, status="indexed",
    )
    db.add_all([lease_doc, walled_doc])
    await db.flush()
    s.lease_doc_id, s.walled_doc_id = lease_doc.id, walled_doc.id

    # Lease chunk matches "lease"; walled chunk matches "nightingale".
    db.add(Chunk(
        document_id=lease_doc.id, matter_id=lease.id, firm_id=firm.id, chunk_index=0,
        content="The lease termination was invalid; $180,000 repaid.",
        page_start=2, page_end=2, token_count=12, embedding=onehot(10),
    ))
    db.add(Chunk(
        document_id=walled_doc.id, matter_id=walled.id, firm_id=firm.id, chunk_index=0,
        content="Project Nightingale confidential settlement of $4,200,000.",
        page_start=1, page_end=1, token_count=10, embedding=onehot(5),
    ))
    await db.commit()

    yield s

    # Teardown: delete firm (cascades to all rows created above).
    firm = await db.get(Firm, s.firm_id)
    if firm is not None:
        await db.delete(firm)
        await db.commit()
