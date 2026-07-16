"""Ingestion pipeline: parse -> chunk -> embed -> suggest metadata -> indexed.

Runs in the Celery worker with a SYNC SQLAlchemy session. `documents.status` is
updated at every step so the UI shows live progress. On ANY exception the
document is marked 'failed' with error_message, and the exception is re-raised
so Celery logs it.

The heavy lifting lives in `run_ingestion()` so seed.py can call it directly
(synchronously) without a running worker.
"""
from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

from app.database import sync_session
from app.models import AuditLog, Chunk, Document, DocumentMetadata
from app.services.chunking import chunk_document
from app.services.embeddings import get_embedder
from app.services.parsing import get_parser
from app.services.storage import get_storage
from app.workers.celery_app import celery_app

log = logging.getLogger(__name__)


def _set_status(session, doc: Document, status: str) -> None:
    doc.status = status
    session.add(doc)
    session.commit()
    log.info("document %s -> %s", doc.id, status)


def run_ingestion(document_id: uuid.UUID | str) -> None:
    document_id = uuid.UUID(str(document_id))
    storage = get_storage()
    parser = get_parser()
    embedder = get_embedder()

    with sync_session() as session:
        doc = session.get(Document, document_id)
        if doc is None:
            raise ValueError(f"Document {document_id} not found")

        try:
            # 1. parsing ----------------------------------------------------
            _set_status(session, doc, "parsing")
            path = storage.full_path(doc.storage_path)
            parsed = parser.parse_file(path, doc.mime_type, doc.filename)
            doc.page_count = parsed.page_count
            session.add(doc)
            session.commit()

            # 2. chunking ---------------------------------------------------
            _set_status(session, doc, "chunking")
            chunks = chunk_document(parsed)
            if not chunks:
                raise ValueError("No extractable text — document produced 0 chunks")

            # 3. embedding --------------------------------------------------
            _set_status(session, doc, "embedding")
            vectors = embedder.embed_documents([c.content for c in chunks])
            # Replace any prior chunks for idempotent re-ingestion.
            session.query(Chunk).filter(Chunk.document_id == doc.id).delete()
            for c, vec in zip(chunks, vectors):
                session.add(
                    Chunk(
                        document_id=doc.id,
                        matter_id=doc.matter_id,
                        firm_id=doc.firm_id,
                        chunk_index=c.chunk_index,
                        content=c.content,
                        page_start=c.page_start,
                        page_end=c.page_end,
                        token_count=c.token_count,
                        embedding=vec,
                    )
                )
            session.commit()

            # 4. metadata (LLM-suggested, human must verify) ---------------
            _suggest_metadata(session, doc, parsed)

            # 5. indexed ----------------------------------------------------
            doc.status = "indexed"
            doc.indexed_at = datetime.now(timezone.utc)
            doc.error_message = None
            session.add(doc)
            session.add(
                AuditLog(
                    firm_id=doc.firm_id,
                    user_id=doc.uploaded_by,
                    action="doc_indexed",
                    entity_type="document",
                    entity_id=doc.id,
                    audit_metadata={"chunks": len(chunks), "pages": doc.page_count},
                )
            )
            session.commit()
            log.info("document %s indexed (%d chunks)", doc.id, len(chunks))

        except Exception as exc:  # noqa: BLE001 — record then re-raise for Celery
            session.rollback()
            doc = session.get(Document, document_id)
            if doc is not None:
                doc.status = "failed"
                doc.error_message = str(exc)[:2000]
                session.add(doc)
                session.commit()
            log.exception("ingestion failed for %s", document_id)
            raise


def _suggest_metadata(session, doc: Document, parsed) -> None:
    """Best-effort: metadata is non-critical and human-verified. If the LLM is
    unavailable (e.g. no API key during seed), store empty unverified metadata
    rather than failing the whole ingestion."""
    full_text = "\n\n".join(p.text for p in parsed.pages)
    suggestion = {"summary": None, "doc_type": None, "parties": [], "tags": []}
    try:
        from app.services.llm import get_llm

        suggestion = get_llm().suggest_metadata(full_text)
    except Exception:  # noqa: BLE001
        log.warning("metadata suggestion skipped for %s (LLM unavailable)", doc.id)

    existing = session.get(DocumentMetadata, doc.id)
    if existing is None:
        existing = DocumentMetadata(document_id=doc.id)
    existing.summary = suggestion.get("summary")
    existing.doc_type = suggestion.get("doc_type")
    existing.parties = suggestion.get("parties") or []
    existing.tags = suggestion.get("tags") or []
    existing.suggested_by = "llm"
    existing.is_verified = False
    existing.verified_by = None
    existing.verified_at = None
    session.add(existing)
    session.commit()


@celery_app.task(name="ingest_document")
def ingest_document(document_id: str) -> str:
    run_ingestion(document_id)
    return str(document_id)
