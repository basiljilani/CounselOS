"""Ingestion: a PDF moves pending -> indexed and produces chunks with page refs.

Uses a synthesized PDF and a fake embedder (no model download). The metadata
LLM step is naturally skipped (no API key) and must not fail ingestion.
"""
from __future__ import annotations

import io
import uuid

import fitz
import pytest

from app.database import sync_session
from app.models import Chunk, Document, Firm, Matter
from app.services import embeddings as embeddings_mod
from app.services.storage import get_storage
from app.workers import tasks as tasks_mod
from tests.conftest import FakeEmbedder


def _make_pdf() -> bytes:
    doc = fitz.open()
    for text in [
        "Page one: this commercial lease agreement concerns Pyrmont premises.",
        "Page two: the tenant repaid the sum after the invalid termination notice.",
    ]:
        page = doc.new_page()
        page.insert_textbox(fitz.Rect(56, 56, 540, 780), text, fontsize=11)
    data = doc.tobytes()
    doc.close()
    return data


@pytest.mark.asyncio
async def test_ingestion_produces_chunks_with_pages(monkeypatch):
    # Fake the embedder everywhere ingestion resolves it.
    monkeypatch.setattr(tasks_mod, "get_embedder", lambda: FakeEmbedder())
    monkeypatch.setattr(embeddings_mod, "get_embedder", lambda: FakeEmbedder())

    firm_id = matter_id = document_id = None
    storage = get_storage()
    try:
        with sync_session() as session:
            firm = Firm(name=f"Ingest Test {uuid.uuid4().hex[:8]}")
            session.add(firm)
            session.flush()
            matter = Matter(firm_id=firm.id, title="M", status="closed")
            session.add(matter)
            session.flush()
            firm_id, matter_id = firm.id, matter.id

            document_id = uuid.uuid4()
            path = storage.save(firm.id, document_id, "sample.pdf", io.BytesIO(_make_pdf()))
            doc = Document(
                id=document_id, firm_id=firm.id, matter_id=matter.id,
                filename="sample.pdf", storage_path=path, mime_type="application/pdf",
                file_size=1, status="pending",
            )
            session.add(doc)
            session.commit()

        tasks_mod.run_ingestion(document_id)

        with sync_session() as session:
            doc = session.get(Document, document_id)
            assert doc.status == "indexed"
            assert doc.page_count == 2
            assert doc.indexed_at is not None
            chunks = session.query(Chunk).filter(Chunk.document_id == document_id).all()
            assert len(chunks) >= 1
            assert all(c.page_start is not None and c.page_end is not None for c in chunks)
            assert all(c.matter_id == matter_id for c in chunks)
    finally:
        with sync_session() as session:
            if firm_id is not None:
                firm = session.get(Firm, firm_id)
                if firm is not None:
                    session.delete(firm)
                    session.commit()
