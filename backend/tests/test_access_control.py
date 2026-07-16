"""CRITICAL: the ethical wall must never leak a walled matter's chunk.

The wall lives in core.access.vector_search (SQL). These tests query at the SQL
layer and via retrieval.search to prove a walled chunk is unreachable by an
associate who lacks the grant — even when it is the PERFECT semantic match.
"""
from __future__ import annotations

import pytest

from app.core import access
from app.services import retrieval
from tests.conftest import FakeEmbedder, RecordingLLM, onehot


@pytest.mark.asyncio
async def test_vector_search_excludes_restricted_for_associate(db, seed):
    # Query vector is the EXACT embedding of the walled chunk (cosine 1.0).
    query_vec = onehot(5)

    accessible = await access.accessible_matter_ids(
        db, firm_id=seed.firm_id, user_id=seed.associate_id, role="associate"
    )
    assert seed.lease_matter_id in accessible
    assert seed.walled_matter_id not in accessible  # never granted

    rows = await access.vector_search(
        db,
        firm_id=seed.firm_id,
        accessible_matter_ids=accessible,
        query_vec=query_vec,
        k=8,
    )
    returned_matters = {r["matter_id"] for r in rows}
    assert seed.walled_matter_id not in returned_matters
    for r in rows:
        assert r["document_id"] != seed.walled_doc_id


@pytest.mark.asyncio
async def test_partner_can_reach_restricted(db, seed):
    query_vec = onehot(5)
    accessible = await access.accessible_matter_ids(
        db, firm_id=seed.firm_id, user_id=seed.partner_id, role="partner"
    )
    assert seed.walled_matter_id in accessible

    rows = await access.vector_search(
        db, firm_id=seed.firm_id, accessible_matter_ids=accessible,
        query_vec=query_vec, k=8,
    )
    assert any(r["document_id"] == seed.walled_doc_id for r in rows)


@pytest.mark.asyncio
async def test_search_pipeline_never_answers_from_walled_matter(db, seed, monkeypatch):
    """End-to-end: associate searches for the walled content. The only matching
    chunk is behind the wall, so retrieval finds nothing above threshold and the
    LLM must NOT be asked to synthesize."""
    llm = RecordingLLM()
    llm.should_not_be_called = True
    monkeypatch.setattr(retrieval, "get_embedder", lambda: FakeEmbedder())
    monkeypatch.setattr(retrieval, "get_llm", lambda: llm)

    user = retrieval.CurrentUser(
        id=seed.associate_id, firm_id=seed.firm_id, role="associate"
    )
    result = await retrieval.search(db, user, "Tell me about Project Nightingale")

    assert result.had_answer is False
    assert result.citations == []
    assert llm.synthesize_calls == 0
