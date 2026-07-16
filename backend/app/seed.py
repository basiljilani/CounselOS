"""Demo seed — a realistic PROPERTY-LAW firm so the Partner dashboard has
substance across every governance panel.

"RooHarbour Property Law": 7 people (one departed), 9 property matters
(2 ethical-walled), ~16 documents across varied pipeline states, ~14 days of
search + audit history, plus recurring firm-wide "no answer" themes that drive
the knowledge-gap panel.

Everything written here is real DB rows. Documents are indexed directly with
locally-computed embeddings (no external calls during seeding), so search works
immediately and the live LLM (Ollama) is only invoked at query time.

Re-runnable. Run:  python -m app.seed
"""
from __future__ import annotations

import io
import random
import uuid
from datetime import datetime, timedelta, timezone

import fitz  # PyMuPDF — synthesize sample PDFs
from sqlalchemy import text

from app.core.security import hash_password
from app.database import sync_session
from app.models import (
    AuditLog,
    Chunk,
    Document,
    DocumentMetadata,
    Firm,
    Matter,
    MatterAccess,
    Query,
    QueryCitation,
    User,
)
from app.services.chunking import chunk_document
from app.services.embeddings import get_embedder
from app.services.parsing import Page, ParsedDocument
from app.services.storage import get_storage

FIRM_NAME = "RooHarbour Property Law"
PASSWORD = "password123"

random.seed(42)
NOW = datetime.now(timezone.utc)


def ago(days: float = 0, hours: float = 0) -> datetime:
    return NOW - timedelta(days=days, hours=hours)


def recent_dt(max_days: int = 14) -> datetime:
    d = min(max_days - 1, abs(random.gauss(0, 4)))
    return NOW - timedelta(days=d, hours=random.uniform(0, 23))


# ── People (email, name, role, is_active). Tom Whitfield has departed. ────
USERS = [
    ("admin@hv.legal", "Eleanor Vale", "admin", True),        # Partner — Head of Property
    ("partner@hv.legal", "Marcus Chen", "partner", True),     # Team Lawyer — Commercial Property
    ("associate@hv.legal", "Sam Okafor", "associate", True),  # Associate
    ("j.rossi@hv.legal", "Julia Rossi", "partner", True),     # Team Lawyer — Development & Planning
    ("d.patel@hv.legal", "Dev Patel", "associate", True),     # Associate
    ("h.nguyen@hv.legal", "Hana Nguyen", "associate", True),  # Associate
    ("t.whitfield@hv.legal", "Tom Whitfield", "associate", False),  # DEPARTED
]
DEPARTED = {e for e, _, _, active in USERS if not active}

# ── Property-law matters ──────────────────────────────────────────────────
MATTERS = [
    dict(key="retail_lease", title="Retail lease dispute — Pyrmont",
         client="Harbourline Pty Ltd", type="commercial_lease", restricted=False,
         created_by="partner@hv.legal",
         grants=["associate@hv.legal", "partner@hv.legal"]),
    dict(key="strata", title="Strata defects levy dispute — Zetland",
         client="SP 92417 Owners Corporation", type="strata", restricted=False,
         created_by="partner@hv.legal",
         grants=["associate@hv.legal", "h.nguyen@hv.legal"]),
    dict(key="easement", title="Right-of-way easement — Mosman",
         client="G. & M. Halloran", type="easement", restricted=False,
         created_by="j.rossi@hv.legal",
         grants=["associate@hv.legal", "j.rossi@hv.legal"]),
    dict(key="adverse", title="Adverse possession claim — Marrickville",
         client="D. Sutherland", type="adverse_possession", restricted=False,
         created_by="j.rossi@hv.legal",
         grants=["d.patel@hv.legal", "h.nguyen@hv.legal"]),
    dict(key="offplan", title="Off-the-plan rescission — Wolli Creek",
         client="Meridian Residential Pty Ltd", type="off_the_plan", restricted=False,
         created_by="j.rossi@hv.legal",
         grants=["d.patel@hv.legal", "j.rossi@hv.legal"]),
    dict(key="boundary", title="Boundary encroachment — Lane Cove",
         client="R. Calloway", type="boundary_dispute", restricted=False,
         created_by="partner@hv.legal",
         grants=["h.nguyen@hv.legal", "partner@hv.legal"]),
    dict(key="mortgagee", title="Mortgagee possession — Blacktown",
         client="Coastline Mutual Bank", type="mortgage_possession", restricted=False,
         created_by="partner@hv.legal",
         grants=["associate@hv.legal", "d.patel@hv.legal", "partner@hv.legal"]),
    dict(key="acquisition", title="Compulsory acquisition — WestConnex corridor",
         client="[RESTRICTED]", type="compulsory_acquisition", restricted=True,
         created_by="j.rossi@hv.legal",
         grants=["j.rossi@hv.legal"]),
    dict(key="foreshore", title="Project Foreshore — confidential land assembly",
         client="[RESTRICTED]", type="development", restricted=True,
         created_by="partner@hv.legal",
         grants=["partner@hv.legal", "j.rossi@hv.legal"]),
]

# ── Documents (uploader defaults to matter creator; some by departed Tom) ──
DOCS: dict[str, list[dict]] = {
    "retail_lease": [
        dict(filename="pyrmont_retail_lease_judgment.pdf", verified=True,
             doc_type="court judgment", parties=["Harbourline Pty Ltd", "Wentworth Retail Group"],
             tags=["retail lease", "termination", "bank guarantee", "NSW"],
             summary="Supreme Court held the lessor's termination invalid for want of 30 days' notice; $180,000 bank guarantee ordered repaid.",
             pages=[
                 "IN THE SUPREME COURT OF NEW SOUTH WALES. Harbourline Pty Ltd v Wentworth Retail Group Pty Ltd. RETAIL LEASE DISPUTE — PYRMONT. The dispute concerns a retail lease over ground-floor premises at 42 Harris Street, Pyrmont. The lessee alleged the lessor unlawfully terminated the lease under the Retail Leases Act and wrongfully drew on a bank guarantee of $180,000.",
                 "The Court found clause 14.2 required 30 days' written notice of any alleged breach before termination. The lessor gave only 9 days' notice, so the purported termination on 3 March was invalid. The lessor was not entitled to call on the bank guarantee where no valid default notice had been served. Orders: termination declared invalid; $180,000 repaid with interest; costs to the plaintiff.",
             ]),
        dict(filename="pyrmont_retail_lease.pdf", verified=True, uploader="t.whitfield@hv.legal",
             doc_type="retail lease", parties=["Harbourline Pty Ltd", "Wentworth Retail Group"],
             tags=["retail lease", "rent review", "outgoings"],
             summary="Executed retail lease; 5-year term, clause 8 rent review (greater of CPI or 3.5%), clause 14 termination procedure.",
             pages=[
                 "RETAIL LEASE. Premises: 42 Harris Street, Pyrmont. Term: five years. Clause 8 (Rent Review): annual increase to the greater of CPI or 3.5%. Clause 12 (Outgoings): lessee to contribute a proportionate share of outgoings. Clause 14 (Default): the lessor must give not less than 30 days' written notice specifying the breach before terminating.",
             ]),
    ],
    "strata": [
        dict(filename="zetland_strata_defect_report.pdf", verified=True, uploader="t.whitfield@hv.legal",
             doc_type="engineer report", parties=["SP 92417 Owners Corporation", "BuildCorp"],
             tags=["strata", "defect", "waterproofing", "common property"],
             summary="Engineer finds systemic waterproofing failure to common property; rectification ~$920,000; special levy contemplated.",
             pages=[
                 "STRATA BUILDING DEFECTS REPORT. Scheme: SP 92417, Zetland. The inspection identified systemic waterproofing failure to the podium and basement common property, non-compliant with AS 4654.2. Water ingress has damaged common property and several lots. Estimated rectification is $920,000. The owners corporation is considering a special levy under the Strata Schemes Management Act to fund rectification and pursue the builder.",
             ]),
        dict(filename="zetland_owners_corp_minutes.pdf", verified=False,
             doc_type="meeting minutes", parties=["SP 92417 Owners Corporation"],
             tags=["strata", "special levy", "AGM"],
             summary="AGM minutes resolving to raise a special levy and commence defect proceedings.",
             pages=[
                 "MINUTES OF EXTRAORDINARY GENERAL MEETING — SP 92417. Resolved: to raise a special levy of $920,000 payable by unit entitlement; to commence proceedings against the builder for defective work; and to engage RooHarbour Property Law.",
             ]),
    ],
    "easement": [
        dict(filename="mosman_easement_deed.pdf", verified=True,
             doc_type="deed of easement", parties=["G. & M. Halloran", "adjoining owner"],
             tags=["easement", "right of way", "s88B", "torrens"],
             summary="Deed granting a right of carriageway; created by s88B instrument on registration of the plan.",
             pages=[
                 "DEED OF EASEMENT — RIGHT OF CARRIAGEWAY. The servient owner grants to the dominant owner a right of carriageway over the strip marked (A) on the plan, 3.0 metres wide. The easement is created by instrument under section 88B of the Conveyancing Act 1919 (NSW) on registration of the deposited plan and burdens the servient tenement in perpetuity.",
             ]),
        dict(filename="mosman_survey_plan.pdf", status="embedding"),
    ],
    "adverse": [
        dict(filename="marrickville_adverse_possession_affidavit.pdf", verified=False,
             doc_type="affidavit", parties=["D. Sutherland"],
             tags=["adverse possession", "limitation", "possessory title"],
             summary="Affidavit of open and continuous possession for 15 years supporting a possessory application under the Real Property Act.",
             pages=[
                 "AFFIDAVIT IN SUPPORT OF POSSESSORY APPLICATION. I have been in open, continuous and exclusive possession of the disputed strip of land adjoining 14 Denison Street, Marrickville, for a period exceeding fifteen years — well beyond the twelve-year limitation period. I have maintained fencing, paid rates, and excluded all others. I apply for a possessory title under the Real Property Act 1900 (NSW).",
             ]),
        dict(filename="marrickville_old_title_scan.pdf", status="failed",
             error="Parse failed: scanned image PDF contained no extractable text (OCR out of scope)."),
    ],
    "offplan": [
        dict(filename="wolli_creek_offplan_contract.pdf", verified=True, uploader="t.whitfield@hv.legal",
             doc_type="contract for sale", parties=["Meridian Residential Pty Ltd", "purchaser"],
             tags=["off the plan", "sunset clause", "deposit", "rescission"],
             summary="Off-the-plan contract; sunset date 30 June; vendor may rescind only with purchaser consent or Supreme Court order.",
             pages=[
                 "CONTRACT FOR SALE OF LAND — OFF THE PLAN. The vendor agrees to sell a proposed lot in an unregistered strata plan. Clause 39 (Sunset): if the plan is not registered by the sunset date of 30 June, either party may rescind. Under the Conveyancing Act, the vendor may only rescind under the sunset clause with the purchaser's written consent or an order of the Supreme Court. Deposit: 10% held by the stakeholder.",
             ]),
        dict(filename="wolli_creek_rescission_notice.pdf", verified=False, uploader="t.whitfield@hv.legal",
             doc_type="rescission notice", parties=["Meridian Residential Pty Ltd", "purchaser"],
             tags=["off the plan", "rescission", "sunset"],
             summary="Vendor's proposed sunset rescission notice; consent not obtained.",
             pages=[
                 "NOTICE OF PROPOSED RESCISSION (SUNSET). The vendor gives notice of intention to rescind under the sunset clause. The purchaser has NOT consented. Absent consent, the vendor requires an order of the Supreme Court demonstrating that rescission is just and equitable.",
             ]),
    ],
    "boundary": [
        dict(filename="lane_cove_encroachment_survey.pdf", verified=True,
             doc_type="survey report", parties=["R. Calloway", "adjoining owner"],
             tags=["boundary", "encroachment", "survey", "dividing fence"],
             summary="Registered surveyor confirms the neighbour's garage encroaches 0.42m over the boundary.",
             pages=[
                 "IDENTIFICATION SURVEY REPORT. The survey of 8 Kullah Parade, Lane Cove confirms that the adjoining owner's brick garage encroaches over the common boundary by 0.42 metres for a length of 6.1 metres. Relief may be sought under the Encroachment of Buildings Act 1922 (NSW), including compensation or an order for removal.",
             ]),
        dict(filename="lane_cove_site_photos.pdf", status="pending"),
    ],
    "mortgagee": [
        dict(filename="blacktown_possession_judgment.pdf", verified=True,
             doc_type="court judgment", parties=["Coastline Mutual Bank", "mortgagor"],
             tags=["mortgage", "possession", "default", "writ"],
             summary="Default judgment for possession granted to the mortgagee after unremedied default; writ of possession to issue.",
             pages=[
                 "JUDGMENT — POSSESSION. The plaintiff mortgagee sued for possession of the mortgaged land at Blacktown following the mortgagor's default. A default notice under section 88 of the National Credit Code was served and not remedied. The Court granted judgment for possession and ordered that a writ of possession issue, stayed for 28 days.",
             ]),
        dict(filename="blacktown_notice_to_vacate.pdf", verified=False,
             doc_type="notice", parties=["Coastline Mutual Bank", "occupant"],
             tags=["possession", "notice to vacate"],
             summary="Notice to vacate served on the occupants following the possession order.",
             pages=[
                 "NOTICE TO VACATE. Following the order for possession, you are required to deliver up vacant possession of the premises within 28 days. The Sheriff may enforce the writ of possession thereafter.",
             ]),
    ],
    "acquisition": [
        dict(filename="westconnex_acquisition_valuation.pdf", verified=False, uploader="t.whitfield@hv.legal",
             doc_type="compensation valuation", parties=["[RESTRICTED]", "acquiring authority"],
             tags=["compulsory acquisition", "just terms", "compensation", "confidential"],
             summary="Valuation of compensation for compulsorily acquired land under the Just Terms Act; market value plus disturbance.",
             pages=[
                 "CONFIDENTIAL — COMPENSATION VALUATION. The subject land was compulsorily acquired for the road corridor. Compensation under the Land Acquisition (Just Terms Compensation) Act 1991 (NSW) comprises market value, disturbance, and solatium. Assessed compensation is $3,150,000. This matter is subject to an ethical wall pending the authority's negotiations.",
             ]),
    ],
    "foreshore": [
        dict(filename="project_foreshore_option_deed.pdf", verified=False,
             doc_type="option deed", parties=["[RESTRICTED]"],
             tags=["development", "land assembly", "option", "confidential"],
             summary="Confidential call-option deed over adjoining sites for a staged land assembly; strict confidentiality regime.",
             pages=[
                 "STRICTLY CONFIDENTIAL — PROJECT FORESHORE. This call-option deed secures rights over three adjoining foreshore sites for a staged land assembly and development. The aggregate option consideration is $6,400,000. The existence and terms are subject to a strict confidentiality regime and an ethical wall; disclosure could prejudice ongoing acquisitions.",
             ]),
    ],
}

# Answerable queries tied to a matter key (so citations are real).
QUERY_POOL = [
    ("retail_lease", "What did the court decide about the retail lease termination?"),
    ("retail_lease", "How is the rent reviewed under the Pyrmont retail lease?"),
    ("retail_lease", "Was the lessor entitled to call on the bank guarantee?"),
    ("strata", "Who is liable for the strata waterproofing defects?"),
    ("strata", "How much is the special levy for the Zetland defects?"),
    ("easement", "What are the terms of the right-of-way easement?"),
    ("easement", "How was the easement created under section 88B?"),
    ("adverse", "How long was the adverse possession relied on?"),
    ("adverse", "What must be shown to establish adverse possession?"),
    ("offplan", "Can the vendor rescind the off-the-plan contract under the sunset clause?"),
    ("offplan", "What does the sunset clause in the Wolli Creek contract provide?"),
    ("boundary", "How far does the boundary encroachment extend?"),
    ("mortgagee", "Was the possession order granted for mortgage default?"),
    ("mortgagee", "What notice was required before the possession order?"),
    ("acquisition", "What compensation is assessed under the Just Terms Act?"),
    ("foreshore", "What are the terms of the land assembly option deed?"),
]

# Recurring firm-wide knowledge GAPS — realistic property questions the closed
# corpus can't answer. (theme, how many times it was asked). Drives the
# "knowledge-gap themes" panel — the strongest "what to invest in" signal.
GAP_THEMES = [
    ("Does the foreign resident capital gains withholding apply to this sale?", 6),
    ("What are the NSW build-to-rent land tax and duty concessions?", 5),
    ("Is there precedent on windfall gains / rezoning value capture in NSW?", 4),
    ("How does the Housing SEPP affect this development application?", 3),
    ("What is our position on short-stay letting (Airbnb) strata by-laws?", 3),
    ("Do we have precedents on embedded network electricity in strata?", 2),
]

ANSWER_STUB = "Based on the retrieved sources, the position is as set out in the cited excerpts [S1]."


def _make_pdf_bytes(pages: list[str]) -> bytes:
    doc = fitz.open()
    for text_ in pages:
        page = doc.new_page()
        page.insert_textbox(fitz.Rect(56, 56, 540, 780), text_, fontsize=11, fontname="helv")
    data = doc.tobytes()
    doc.close()
    return data


def seed() -> None:
    embedder = get_embedder()
    storage = get_storage()

    with sync_session() as s:
        # Wipe prior seed firm in FK-safe order (NO ACTION user FKs). Includes
        # earlier demo-firm names so re-seeding after a rename leaves no orphan.
        fids = []
        for old_name in (FIRM_NAME, "Harbour & Vale Property Law", "Harbour & Vale Legal"):
            fids += [r[0] for r in s.execute(
                text("SELECT id FROM firms WHERE name = :n"), {"n": old_name}).all()]
        if fids:
            for stmt in [
                "DELETE FROM audit_log WHERE firm_id = ANY(:f)",
                "DELETE FROM query_citations WHERE query_id IN (SELECT id FROM queries WHERE firm_id = ANY(:f))",
                "DELETE FROM queries WHERE firm_id = ANY(:f)",
                "DELETE FROM chunks WHERE firm_id = ANY(:f)",
                "DELETE FROM matter_access WHERE matter_id IN (SELECT id FROM matters WHERE firm_id = ANY(:f))",
                "DELETE FROM document_metadata WHERE document_id IN (SELECT id FROM documents WHERE firm_id = ANY(:f))",
                "DELETE FROM documents WHERE firm_id = ANY(:f)",
                "DELETE FROM matters WHERE firm_id = ANY(:f)",
                "DELETE FROM users WHERE firm_id = ANY(:f)",
                "DELETE FROM firms WHERE id = ANY(:f)",
            ]:
                s.execute(text(stmt), {"f": fids})
            s.commit()
            print("Removed existing seed firm(s).")

        firm = Firm(name=FIRM_NAME)
        s.add(firm)
        s.flush()

        users: dict[str, User] = {}
        for email, name, role, active in USERS:
            u = User(firm_id=firm.id, email=email, full_name=name,
                     password_hash=hash_password(PASSWORD), role=role,
                     is_active=active, created_at=ago(days=180 if not active else 60))
            s.add(u)
            users[email] = u
        s.flush()

        matters: dict[str, Matter] = {}
        restricted_keys: set[str] = set()
        grants_by_key: dict[str, list[str]] = {}
        for spec in MATTERS:
            m = Matter(
                firm_id=firm.id, title=spec["title"], client_name=spec["client"],
                matter_type=spec["type"], jurisdiction="NSW", status="closed",
                is_restricted=spec["restricted"], created_by=users[spec["created_by"]].id,
                opened_at=ago(days=320).date(), closed_at=ago(days=25).date(),
                created_at=ago(days=random.randint(60, 220)),
            )
            s.add(m)
            matters[spec["key"]] = m
            grants_by_key[spec["key"]] = spec["grants"]
            if spec["restricted"]:
                restricted_keys.add(spec["key"])
        s.flush()

        for key, emails in grants_by_key.items():
            for email in emails:
                s.add(MatterAccess(matter_id=matters[key].id, user_id=users[email].id,
                                   granted_by=matters[key].created_by,
                                   granted_at=ago(days=random.randint(20, 120))))
        s.flush()

        chunks_by_key: dict[str, list[Chunk]] = {k: [] for k in matters}
        indexed_count = 0
        for key, doc_specs in DOCS.items():
            matter = matters[key]
            for spec in doc_specs:
                status = spec.get("status", "indexed")
                did = uuid.uuid4()
                uploader_email = spec.get("uploader")
                uploaded_by = users[uploader_email].id if uploader_email else matter.created_by
                # Departed users' uploads are older (pre-departure).
                created = ago(days=random.randint(70, 150)) if uploader_email in DEPARTED else recent_dt()
                if status == "indexed":
                    pdf = _make_pdf_bytes(spec["pages"])
                    path = storage.save(firm.id, did, spec["filename"], io.BytesIO(pdf))
                    parsed = ParsedDocument(pages=[Page(page_number=i + 1, text=t)
                                                   for i, t in enumerate(spec["pages"])])
                    doc = Document(id=did, firm_id=firm.id, matter_id=matter.id,
                                   filename=spec["filename"], storage_path=path,
                                   mime_type="application/pdf", file_size=len(pdf),
                                   page_count=len(spec["pages"]), status="indexed",
                                   uploaded_by=uploaded_by, created_at=created,
                                   indexed_at=created + timedelta(minutes=2))
                    s.add(doc)
                    s.flush()
                    tchunks = chunk_document(parsed)
                    vectors = embedder.embed_documents([c.content for c in tchunks])
                    for c, vec in zip(tchunks, vectors):
                        ch = Chunk(document_id=doc.id, matter_id=matter.id, firm_id=firm.id,
                                   chunk_index=c.chunk_index, content=c.content,
                                   page_start=c.page_start, page_end=c.page_end,
                                   token_count=c.token_count, embedding=vec, created_at=created)
                        s.add(ch)
                        chunks_by_key[key].append(ch)
                    verified = spec.get("verified", False)
                    verifier = users["j.rossi@hv.legal"]
                    s.add(DocumentMetadata(
                        document_id=doc.id, summary=spec.get("summary"),
                        doc_type=spec.get("doc_type"), parties=spec.get("parties", []),
                        tags=spec.get("tags", []),
                        suggested_by="human" if verified else "llm", is_verified=verified,
                        verified_by=verifier.id if verified else None,
                        verified_at=(created + timedelta(hours=6)) if verified else None))
                    indexed_count += 1
                    s.add(AuditLog(firm_id=firm.id, user_id=uploaded_by, action="doc_upload",
                                   entity_type="document", entity_id=doc.id,
                                   audit_metadata={"filename": spec["filename"]}, created_at=created))
                    s.add(AuditLog(firm_id=firm.id, user_id=uploaded_by, action="doc_indexed",
                                   entity_type="document", entity_id=doc.id,
                                   audit_metadata={"chunks": len(tchunks), "pages": len(spec["pages"])},
                                   created_at=created + timedelta(minutes=2)))
                    if verified:
                        s.add(AuditLog(firm_id=firm.id, user_id=verifier.id, action="verify_metadata",
                                       entity_type="document", entity_id=doc.id,
                                       audit_metadata={}, created_at=created + timedelta(hours=6)))
                else:
                    pdf = _make_pdf_bytes([f"{spec['filename']} (processing)"])
                    path = storage.save(firm.id, did, spec["filename"], io.BytesIO(pdf))
                    s.add(Document(id=did, firm_id=firm.id, matter_id=matter.id,
                                   filename=spec["filename"], storage_path=path,
                                   mime_type="application/pdf", file_size=len(pdf),
                                   page_count=None, status=status, error_message=spec.get("error"),
                                   uploaded_by=uploaded_by, created_at=recent_dt(4)))
                    s.add(AuditLog(firm_id=firm.id, user_id=uploaded_by, action="doc_upload",
                                   entity_type="document", entity_id=did,
                                   audit_metadata={"filename": spec["filename"]}, created_at=recent_dt(4)))
        s.flush()

        def accessible(role: str, email: str) -> list[str]:
            keys = {k for k, emails in grants_by_key.items() if email in emails}
            if role in ("partner", "admin"):
                keys |= {k for k in matters if k not in restricted_keys}
            return [k for k in keys if chunks_by_key[k]]

        active_emails = [e for e, _, _, active in USERS if active]

        # Sign-in history (active users only)
        for email in active_emails:
            for _ in range(random.randint(2, 6)):
                s.add(AuditLog(firm_id=firm.id, user_id=users[email].id, action="login",
                               entity_type="user", entity_id=users[email].id,
                               audit_metadata={}, created_at=recent_dt()))

        # Answerable search history (+ citations + audit)
        for _ in range(50):
            email = random.choice(active_emails)
            role = next(r for e, _, r, _ in USERS if e == email)
            keys = accessible(role, email)
            if not keys:
                continue
            when = recent_dt()
            key = random.choice(keys)
            candidates = [qt for mk, qt in QUERY_POOL if mk == key]
            qtext = random.choice(candidates) if candidates else "Summarise the key findings in this matter."
            q = Query(firm_id=firm.id, user_id=users[email].id, query_text=qtext,
                      answer_text=ANSWER_STUB, had_answer=True, created_at=when)
            s.add(q)
            s.flush()
            for rank, ch in enumerate(chunks_by_key[key][:2], start=1):
                s.add(QueryCitation(query_id=q.id, chunk_id=ch.id, document_id=ch.document_id,
                                    rank=rank, score=round(random.uniform(0.55, 0.92), 4)))
            s.add(AuditLog(firm_id=firm.id, user_id=users[email].id, action="search",
                           entity_type="query", entity_id=q.id,
                           audit_metadata={"had_answer": True, "citations": min(2, len(chunks_by_key[key]))},
                           created_at=when))

        # Knowledge-gap (no-answer) history — recurring themes with real counts.
        for theme, n in GAP_THEMES:
            for _ in range(n):
                email = random.choice(active_emails)
                when = recent_dt()
                q = Query(firm_id=firm.id, user_id=users[email].id, query_text=theme,
                          answer_text=None, had_answer=False, created_at=when)
                s.add(q)
                s.flush()
                s.add(AuditLog(firm_id=firm.id, user_id=users[email].id, action="search",
                               entity_type="query", entity_id=q.id,
                               audit_metadata={"had_answer": False}, created_at=when))

        # A few document opens + a grant event for the timeline
        for _ in range(6):
            key = random.choice([k for k in matters if chunks_by_key[k]])
            ch = chunks_by_key[key][0]
            viewer = users[random.choice(grants_by_key[key])]
            s.add(AuditLog(firm_id=firm.id, user_id=viewer.id, action="doc_view",
                           entity_type="document", entity_id=ch.document_id,
                           audit_metadata={}, created_at=recent_dt(7)))
        s.add(AuditLog(firm_id=firm.id, user_id=users["admin@hv.legal"].id,
                       action="deactivate_user", entity_type="user",
                       entity_id=users["t.whitfield@hv.legal"].id,
                       audit_metadata={}, created_at=ago(days=20)))

        s.commit()

    print(f"Seeded '{FIRM_NAME}': {len(USERS)} users (1 departed), {len(MATTERS)} matters "
          f"({len(restricted_keys)} walled), {indexed_count} indexed documents.")

    from app.seed_research import seed_research
    seed_research()

    print(f"\nDemo logins (password '{PASSWORD}'):")
    print("  admin@hv.legal     — Partner (firm-wide oversight)")
    print("  partner@hv.legal   — Team Lawyer")
    print("  associate@hv.legal — Associate")


if __name__ == "__main__":
    seed()
