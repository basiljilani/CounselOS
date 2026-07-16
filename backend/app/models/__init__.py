"""SQLAlchemy models — imported here so Alembic's autogenerate and the app
see every table via a single import of `app.models`.
"""
from app.models.audit import AuditLog
from app.models.chunk import Chunk
from app.models.document import Document, DocumentMetadata
from app.models.firm import Firm
from app.models.matter import Matter, MatterAccess
from app.models.query import Query, QueryCitation
from app.models.research import ResearchItem
from app.models.user import User

__all__ = [
    "Firm",
    "User",
    "Matter",
    "MatterAccess",
    "Document",
    "DocumentMetadata",
    "Chunk",
    "Query",
    "QueryCitation",
    "AuditLog",
    "ResearchItem",
]
