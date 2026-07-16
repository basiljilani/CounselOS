from __future__ import annotations

import os
import uuid
from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import assert_can_access, get_current_user
from app.database import get_db
from app.models import Document, DocumentMetadata, User
from app.schemas.document import (
    DocumentDetailOut,
    DocumentMetadataOut,
    DocumentOut,
    MetadataVerifyRequest,
)
from app.services.audit import write_audit
from app.services.parsing import CompositeParser
from app.services.storage import get_storage

router = APIRouter(prefix="/api", tags=["documents"])

_ALLOWED = CompositeParser()


@router.post(
    "/matters/{matter_id}/documents",
    response_model=DocumentOut,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    matter_id: uuid.UUID,
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await assert_can_access(db, user, matter_id)

    filename = file.filename or "upload"
    mime = file.content_type or "application/octet-stream"
    if not _ALLOWED.supports(mime, filename):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only PDF and DOCX documents are supported",
        )

    document_id = uuid.uuid4()
    storage = get_storage()
    storage_path = storage.save(user.firm_id, document_id, filename, file.file)
    size = os.path.getsize(storage.full_path(storage_path))

    doc = Document(
        id=document_id,
        firm_id=user.firm_id,
        matter_id=matter_id,
        filename=filename,
        storage_path=storage_path,
        mime_type=mime,
        file_size=size,
        status="pending",
        uploaded_by=user.id,
    )
    db.add(doc)
    await write_audit(
        db, firm_id=user.firm_id, user_id=user.id, action="doc_upload",
        entity_type="document", entity_id=document_id,
        metadata={"filename": filename, "matter_id": str(matter_id)},
    )
    await db.commit()
    await db.refresh(doc)

    # Enqueue asynchronous ingestion (parse -> chunk -> embed -> index).
    from app.workers.tasks import ingest_document

    ingest_document.delay(str(document_id))
    return doc


@router.get("/matters/{matter_id}/documents", response_model=list[DocumentOut])
async def list_documents(
    matter_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await assert_can_access(db, user, matter_id)
    result = await db.execute(
        select(Document)
        .where(Document.matter_id == matter_id)
        .order_by(Document.created_at.desc())
    )
    return list(result.scalars().all())


async def _load_accessible_document(
    document_id: uuid.UUID, user: User, db: AsyncSession
) -> Document:
    doc = await db.get(Document, document_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    # Access is checked against the document's matter (raises 404 on denial).
    await assert_can_access(db, user, doc.matter_id)
    return doc


@router.get("/documents/{document_id}", response_model=DocumentDetailOut)
async def get_document(
    document_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = await _load_accessible_document(document_id, user, db)
    meta = await db.get(DocumentMetadata, document_id)
    out = DocumentDetailOut.model_validate(doc)
    if meta is not None:
        out.doc_metadata = DocumentMetadataOut.model_validate(meta)
    return out


@router.get("/documents/{document_id}/file")
async def download_document(
    document_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = await _load_accessible_document(document_id, user, db)
    await write_audit(
        db, firm_id=user.firm_id, user_id=user.id, action="doc_view",
        entity_type="document", entity_id=doc.id,
        metadata={"filename": doc.filename},
    )
    await db.commit()
    storage = get_storage()
    return FileResponse(
        path=storage.full_path(doc.storage_path),
        media_type=doc.mime_type,
        filename=doc.filename,
    )


@router.post(
    "/documents/{document_id}/metadata/verify", response_model=DocumentMetadataOut
)
async def verify_metadata(
    document_id: uuid.UUID,
    body: MetadataVerifyRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """A lawyer confirms (and optionally edits) the LLM-suggested metadata.
    Sets is_verified=true with verified_by/at. Admins may verify too."""
    if user.role not in ("partner", "associate", "admin"):
        raise HTTPException(status_code=403, detail="Insufficient role")
    doc = await _load_accessible_document(document_id, user, db)

    meta = await db.get(DocumentMetadata, document_id)
    if meta is None:
        meta = DocumentMetadata(document_id=document_id)
        db.add(meta)

    if body.summary is not None:
        meta.summary = body.summary
    if body.doc_type is not None:
        meta.doc_type = body.doc_type
    if body.parties is not None:
        meta.parties = body.parties
    if body.tags is not None:
        meta.tags = body.tags
    # Any human edit means the metadata is now human-authored.
    if any(v is not None for v in (body.summary, body.doc_type, body.parties, body.tags)):
        meta.suggested_by = "human"
    meta.is_verified = True
    meta.verified_by = user.id
    meta.verified_at = datetime.now(timezone.utc)

    await write_audit(
        db, firm_id=user.firm_id, user_id=user.id, action="verify_metadata",
        entity_type="document", entity_id=doc.id,
    )
    await db.commit()
    await db.refresh(meta)
    return DocumentMetadataOut.model_validate(meta)
