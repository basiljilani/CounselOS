"""Grounding: no relevant context => the exact "no answer" string and NO LLM
call; a relevant query => an answer whose [S#] markers map to real docs+pages.
"""
from __future__ import annotations

import pytest

from app.services import retrieval
from app.services.llm import NO_ANSWER_TEXT
from tests.conftest import FakeEmbedder, RecordingLLM


@pytest.mark.asyncio
async def test_no_relevant_material_returns_no_answer_without_llm(db, seed, monkeypatch):
    llm = RecordingLLM()
    llm.should_not_be_called = True
    monkeypatch.setattr(retrieval, "get_embedder", lambda: FakeEmbedder())
    monkeypatch.setattr(retrieval, "get_llm", lambda: llm)

    user = retrieval.CurrentUser(
        id=seed.associate_id, firm_id=seed.firm_id, role="associate"
    )
    # "unrelated" maps to a slot orthogonal to every stored chunk -> score ~0.
    result = await retrieval.search(db, user, "something entirely unrelated topic")

    assert result.had_answer is False
    assert result.answer == NO_ANSWER_TEXT
    assert llm.synthesize_calls == 0


@pytest.mark.asyncio
async def test_relevant_query_returns_mapped_citations(db, seed, monkeypatch):
    llm = RecordingLLM(answer="The termination was invalid and $180,000 was repaid [S1].")
    monkeypatch.setattr(retrieval, "get_embedder", lambda: FakeEmbedder())
    monkeypatch.setattr(retrieval, "get_llm", lambda: llm)

    user = retrieval.CurrentUser(
        id=seed.associate_id, firm_id=seed.firm_id, role="associate"
    )
    result = await retrieval.search(db, user, "What happened with the lease termination?")

    assert result.had_answer is True
    assert llm.synthesize_calls == 1
    assert len(result.citations) == 1
    cite = result.citations[0]
    assert cite.marker == "S1"
    assert cite.document_id == seed.lease_doc_id
    assert cite.filename == "lease.pdf"
    assert cite.page_start == 2 and cite.page_end == 2
    assert cite.score > 0.9  # exact onehot match


@pytest.mark.asyncio
async def test_llm_no_answer_string_is_respected(db, seed, monkeypatch):
    """If the model itself returns the exact no-answer string, we record it as
    'no answer' with no citations."""
    llm = RecordingLLM(answer=NO_ANSWER_TEXT)
    monkeypatch.setattr(retrieval, "get_embedder", lambda: FakeEmbedder())
    monkeypatch.setattr(retrieval, "get_llm", lambda: llm)

    user = retrieval.CurrentUser(
        id=seed.associate_id, firm_id=seed.firm_id, role="associate"
    )
    result = await retrieval.search(db, user, "What happened with the lease termination?")

    assert result.had_answer is False
    assert result.citations == []
