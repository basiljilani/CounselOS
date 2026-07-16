"""Storage interface + LocalStorage impl.

Sovereignty: files live on the local filesystem behind this interface. An
S3Storage implementing the same Protocol can be dropped in later with no
call-site changes (documents API and worker only touch `Storage`).
"""
from __future__ import annotations

import os
import shutil
import uuid
from pathlib import Path
from typing import BinaryIO, Protocol

from app.config import settings


class Storage(Protocol):
    def save(self, firm_id: uuid.UUID, document_id: uuid.UUID, filename: str, data: BinaryIO) -> str:
        """Persist raw bytes; return an opaque storage_path."""
        ...

    def open(self, storage_path: str) -> BinaryIO:
        ...

    def full_path(self, storage_path: str) -> str:
        ...

    def delete(self, storage_path: str) -> None:
        ...


class LocalStorage:
    """Layout: <STORAGE_DIR>/<firm_id>/<document_id>/original<ext>

    storage_path is stored relative to STORAGE_DIR so the base dir can move.
    """

    def __init__(self, base_dir: str | None = None) -> None:
        self.base_dir = Path(base_dir or settings.storage_dir).resolve()
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def save(
        self,
        firm_id: uuid.UUID,
        document_id: uuid.UUID,
        filename: str,
        data: BinaryIO,
    ) -> str:
        ext = os.path.splitext(filename)[1].lower()
        rel = Path(str(firm_id)) / str(document_id) / f"original{ext}"
        dest = self.base_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        with open(dest, "wb") as f:
            shutil.copyfileobj(data, f)
        return str(rel)

    def full_path(self, storage_path: str) -> str:
        return str(self.base_dir / storage_path)

    def open(self, storage_path: str) -> BinaryIO:
        return open(self.full_path(storage_path), "rb")

    def delete(self, storage_path: str) -> None:
        p = self.base_dir / storage_path
        if p.exists():
            p.unlink()


def get_storage() -> Storage:
    return LocalStorage()
