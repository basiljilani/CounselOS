"""Dashboard analytics — every number here is computed from real rows.

Consistent with the product ethos (grounded, never fabricated): the dashboard
aggregates only what exists in the database, and every matter-scoped figure is
filtered through the ethical wall (`accessible_matter_ids`). A user can never
see counts, searches, or activity from a matter they cannot access.

Role-aware scope:
  - associate: their own accessible matters, their own searches/activity.
  - partner/admin: firm-wide searches/activity + a compliance panel.
  - admin: additionally, user roster counts.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core import access
from app.database import get_db
from app.models import User

router = APIRouter(prefix="/api", tags=["dashboard"])

_STATUSES = ["pending", "parsing", "chunking", "embedding", "indexed", "failed"]


@router.get("/dashboard")
async def dashboard(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    firm_wide = user.role in ("partner", "admin")
    # Partner (admin) gets firm-wide GOVERNANCE oversight: the dashboard counts
    # every matter in the firm, including ethical-walled ones (flagged), so a
    # managing partner can oversee the whole firm. This is oversight only —
    # document RETRIEVAL (search) remains strictly wall-enforced in SQL and is
    # never widened here.
    oversight = user.role == "admin"

    if oversight:
        matter_ids = [
            row[0]
            for row in (
                await db.execute(
                    text("SELECT id FROM matters WHERE firm_id = :firm"),
                    {"firm": user.firm_id},
                )
            ).all()
        ]
    else:
        matter_ids = await access.accessible_matter_ids(
            db, firm_id=user.firm_id, user_id=user.id, role=user.role
        )

    payload: dict = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "role": user.role,
        "firm_wide": firm_wide,
        "oversight": oversight,
        "user_name": user.full_name,
    }

    # ── Ethical-wall-scoped document / chunk / verification figures ────────
    ingestion = {s: 0 for s in _STATUSES}
    total_chunks = 0
    verified_meta = unverified_meta = 0
    restricted = 0
    matters_rows: list[dict] = []
    matters_indexed = matters_pending = matters_empty = 0

    if matter_ids:
        params = {"ids": matter_ids}

        restricted = (
            await db.execute(
                text(
                    "SELECT count(*) FROM matters "
                    "WHERE id = ANY(:ids) AND is_restricted"
                ),
                params,
            )
        ).scalar_one()

        for status_val, cnt in (
            await db.execute(
                text(
                    "SELECT status, count(*) FROM documents "
                    "WHERE matter_id = ANY(:ids) GROUP BY status"
                ),
                params,
            )
        ).all():
            ingestion[status_val] = cnt

        total_chunks = (
            await db.execute(
                text("SELECT count(*) FROM chunks WHERE matter_id = ANY(:ids)"),
                params,
            )
        ).scalar_one()

        vrow = (
            await db.execute(
                text(
                    "SELECT "
                    "count(*) FILTER (WHERE dm.is_verified) AS verified, "
                    "count(*) FILTER (WHERE NOT dm.is_verified) AS unverified "
                    "FROM document_metadata dm "
                    "JOIN documents d ON d.id = dm.document_id "
                    "WHERE d.matter_id = ANY(:ids)"
                ),
                params,
            )
        ).one()
        verified_meta, unverified_meta = vrow.verified, vrow.unverified

        # Per-matter document + indexed counts...
        mrows = (
            await db.execute(
                text(
                    "SELECT m.id, m.title, m.is_restricted, m.matter_type, m.status, "
                    "count(d.id) AS documents, "
                    "count(d.id) FILTER (WHERE d.status = 'indexed') AS indexed "
                    "FROM matters m LEFT JOIN documents d ON d.matter_id = m.id "
                    "WHERE m.id = ANY(:ids) GROUP BY m.id"
                ),
                params,
            )
        ).all()
        # ...and chunk counts per matter (separate query avoids a join fan-out).
        chunk_by_matter = {
            row.matter_id: row.cnt
            for row in (
                await db.execute(
                    text(
                        "SELECT matter_id, count(*) AS cnt FROM chunks "
                        "WHERE matter_id = ANY(:ids) GROUP BY matter_id"
                    ),
                    params,
                )
            ).all()
        }
        matters_rows = [
            {
                "id": str(r.id),
                "title": r.title,
                "is_restricted": r.is_restricted,
                "matter_type": r.matter_type,
                "status": r.status,
                "documents": r.documents,
                "indexed": r.indexed,
                "chunks": chunk_by_matter.get(r.id, 0),
            }
            for r in mrows
        ]
        matters_rows.sort(key=lambda m: (m["documents"], m["chunks"]), reverse=True)

        # Knowledge-base health: classify each matter's indexing state.
        for m in matters_rows:
            if m["documents"] == 0:
                matters_empty += 1
            elif m["indexed"] == m["documents"]:
                matters_indexed += 1
            else:
                matters_pending += 1

    total_documents = sum(ingestion.values())
    indexed_documents = ingestion["indexed"]
    failed_documents = ingestion["failed"]
    processing_documents = total_documents - indexed_documents - failed_documents

    # ── Search analytics (scoped by role) ─────────────────────────────────
    q_scope = "q.firm_id = :firm"
    q_params: dict = {"firm": user.firm_id}
    if not firm_wide:
        q_scope += " AND q.user_id = :uid"
        q_params["uid"] = user.id

    srow = (
        await db.execute(
            text(
                f"SELECT count(*) AS total, "
                f"count(*) FILTER (WHERE q.had_answer) AS answered "
                f"FROM queries q WHERE {q_scope}"
            ),
            q_params,
        )
    ).one()
    total_searches, answered_searches = srow.total, srow.answered
    answer_rate = (answered_searches / total_searches) if total_searches else 0.0

    # 14-day daily search volume, filled so the client gets a dense series.
    daily_raw = {
        r.day: (r.total, r.answered)
        for r in (
            await db.execute(
                text(
                    f"SELECT date_trunc('day', q.created_at)::date AS day, "
                    f"count(*) AS total, "
                    f"count(*) FILTER (WHERE q.had_answer) AS answered "
                    f"FROM queries q "
                    f"WHERE {q_scope} AND q.created_at >= (now() - interval '13 days') "
                    f"GROUP BY 1"
                ),
                q_params,
            )
        ).all()
    }
    today = date.today()
    search_daily = []
    for i in range(13, -1, -1):
        d = today - timedelta(days=i)
        total, answered = daily_raw.get(d, (0, 0))
        search_daily.append(
            {"day": d.isoformat(), "total": total, "answered": answered}
        )

    recent_searches = [
        {
            "query_text": r.query_text,
            "had_answer": r.had_answer,
            "created_at": r.created_at.isoformat(),
            "citations": r.citations,
            "user_name": r.full_name,
        }
        for r in (
            await db.execute(
                text(
                    f"SELECT q.query_text, q.had_answer, q.created_at, u.full_name, "
                    f"(SELECT count(*) FROM query_citations qc WHERE qc.query_id = q.id) "
                    f"AS citations "
                    f"FROM queries q JOIN users u ON u.id = q.user_id "
                    f"WHERE {q_scope} ORDER BY q.created_at DESC LIMIT 8"
                ),
                q_params,
            )
        ).all()
    ]

    # ── Activity timeline (audit log, scoped) ─────────────────────────────
    a_scope = "a.firm_id = :firm"
    a_params: dict = {"firm": user.firm_id}
    if not firm_wide:
        a_scope += " AND a.user_id = :uid"
        a_params["uid"] = user.id

    activity = [
        {
            "action": r.action,
            "entity_type": r.entity_type,
            "created_at": r.created_at.isoformat(),
            "user_name": r.full_name,
            "metadata": r.metadata or {},
        }
        for r in (
            await db.execute(
                text(
                    f"SELECT a.action, a.entity_type, a.created_at, a.metadata, "
                    f"u.full_name FROM audit_log a "
                    f"LEFT JOIN users u ON u.id = a.user_id "
                    f"WHERE {a_scope} ORDER BY a.created_at DESC LIMIT 14"
                ),
                a_params,
            )
        ).all()
    ]

    # ── Adoption: active users (firm) ─────────────────────────────────────
    active_users_30d = (
        await db.execute(
            text(
                "SELECT count(DISTINCT user_id) FROM audit_log "
                "WHERE firm_id = :f AND user_id IS NOT NULL "
                "AND created_at >= (now() - interval '30 days')"
            ),
            {"f": user.firm_id},
        )
    ).scalar_one()
    firm_total_users = (
        await db.execute(
            text("SELECT count(*) FROM users WHERE firm_id = :f"),
            {"f": user.firm_id},
        )
    ).scalar_one()
    firm_active_users = (
        await db.execute(
            text("SELECT count(*) FROM users WHERE firm_id = :f AND is_active"),
            {"f": user.firm_id},
        )
    ).scalar_one()

    payload["kpis"] = {
        "accessible_matters": len(matter_ids),
        "restricted_matters": int(restricted),
        "total_documents": total_documents,
        "indexed_documents": indexed_documents,
        "failed_documents": failed_documents,
        "processing_documents": processing_documents,
        "total_chunks": int(total_chunks),
        "total_searches": total_searches,
        "answered_searches": answered_searches,
        "answer_rate": round(answer_rate, 4),
        "verified_metadata": verified_meta,
        "unverified_metadata": unverified_meta,
        "active_users_30d": int(active_users_30d),
        "firm_active_users": int(firm_active_users),
        "firm_total_users": int(firm_total_users),
    }
    payload["knowledge_base"] = {
        "matters_indexed": matters_indexed,
        "matters_pending": matters_pending,
        "matters_empty": matters_empty,
        "documents_indexed": indexed_documents,
        "documents_failed": failed_documents,
        "documents_processing": processing_documents,
        "corpus_chunks": int(total_chunks),
    }
    payload["ingestion_by_status"] = ingestion
    payload["search_daily"] = search_daily
    payload["recent_searches"] = recent_searches
    payload["matters"] = matters_rows
    payload["activity"] = activity

    # ── Compliance panel (partner/admin) ──────────────────────────────────
    if firm_wide:
        counts = {
            r.action: r.cnt
            for r in (
                await db.execute(
                    text(
                        "SELECT action, count(*) AS cnt FROM audit_log "
                        "WHERE firm_id = :firm "
                        "AND created_at >= (now() - interval '7 days') "
                        "GROUP BY action"
                    ),
                    {"firm": user.firm_id},
                )
            ).all()
        }
        payload["compliance"] = {
            "logins_7d": counts.get("login", 0),
            "searches_7d": counts.get("search", 0),
            "doc_views_7d": counts.get("doc_view", 0),
            "doc_uploads_7d": counts.get("doc_upload", 0),
            "access_grants_7d": counts.get("grant_access", 0),
            "total_events_7d": sum(counts.values()),
        }

    # ── User roster (admin only) ──────────────────────────────────────────
    if user.role == "admin":
        roles = {
            r.role: r.cnt
            for r in (
                await db.execute(
                    text(
                        "SELECT role, count(*) AS cnt FROM users "
                        "WHERE firm_id = :firm GROUP BY role"
                    ),
                    {"firm": user.firm_id},
                )
            ).all()
        }
        payload["users_by_role"] = {
            "admin": roles.get("admin", 0),
            "partner": roles.get("partner", 0),
            "associate": roles.get("associate", 0),
        }
        payload["total_users"] = sum(roles.values())

    # ── Knowledge-gap themes: top firm-wide no-answer queries ─────────────
    # The strongest "what should we invest in / acquire" signal — recurring
    # questions the firm's own corpus could not answer.
    if firm_wide:
        payload["knowledge_gaps"] = [
            {
                "query_text": r.query_text,
                "count": r.c,
                "last_seen": r.last.isoformat(),
            }
            for r in (
                await db.execute(
                    text(
                        "SELECT query_text, count(*) AS c, max(created_at) AS last "
                        "FROM queries WHERE firm_id = :f AND had_answer = false "
                        "GROUP BY query_text ORDER BY c DESC, last DESC LIMIT 8"
                    ),
                    {"f": user.firm_id},
                )
            ).all()
        ]

    # ── Access governance register (Partner oversight) ────────────────────
    # Every ethical-walled matter and WHO can access it — existence and
    # membership only, never contents.
    if oversight:
        reg: dict[str, dict] = {}
        for r in (
            await db.execute(
                text(
                    "SELECT m.id, m.title, m.matter_type, u.full_name, u.role, "
                    "u.is_active FROM matters m "
                    "JOIN matter_access ma ON ma.matter_id = m.id "
                    "JOIN users u ON u.id = ma.user_id "
                    "WHERE m.firm_id = :f AND m.is_restricted "
                    "ORDER BY m.title, u.full_name"
                ),
                {"f": user.firm_id},
            )
        ).all():
            entry = reg.setdefault(
                str(r.id),
                {"matter_id": str(r.id), "title": r.title, "matter_type": r.matter_type, "members": []},
            )
            entry["members"].append(
                {"name": r.full_name, "role": r.role, "is_active": r.is_active}
            )
        payload["access_register"] = list(reg.values())

        # ── Knowledge retention: departed users' still-searchable content ──
        departed = (
            await db.execute(
                text(
                    "SELECT id, full_name, role FROM users "
                    "WHERE firm_id = :f AND NOT is_active"
                ),
                {"f": user.firm_id},
            )
        ).all()
        retention_items = []
        at_risk_docs = at_risk_chunks = 0
        if departed:
            dids = [d.id for d in departed]
            stats = {
                r.uploaded_by: (r.docs, r.chunks)
                for r in (
                    await db.execute(
                        text(
                            "SELECT d.uploaded_by, count(DISTINCT d.id) AS docs, "
                            "count(c.id) AS chunks FROM documents d "
                            "LEFT JOIN chunks c ON c.document_id = d.id "
                            "WHERE d.firm_id = :f AND d.status = 'indexed' "
                            "AND d.uploaded_by = ANY(:ids) GROUP BY d.uploaded_by"
                        ),
                        {"f": user.firm_id, "ids": dids},
                    )
                ).all()
            }
            for d in departed:
                docs, chunks = stats.get(d.id, (0, 0))
                at_risk_docs += docs
                at_risk_chunks += chunks
                retention_items.append(
                    {
                        "name": d.full_name,
                        "role": d.role,
                        "documents": docs,
                        "chunks": chunks,
                    }
                )
            retention_items.sort(key=lambda x: x["documents"], reverse=True)
        payload["retention"] = {
            "departed_users": len(departed),
            "at_risk_documents": at_risk_docs,
            "at_risk_chunks": at_risk_chunks,
            "items": retention_items,
        }

    return payload
