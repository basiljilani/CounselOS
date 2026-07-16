"""Seeds the research_items library from app/services/research_data.py — real,
sourced NSW property-law case law and legislation, embedded locally.

Idempotent: clears and reinserts every run.  Run:  python -m app.seed_research
(also called automatically from app/seed.py so `python -m app.seed` covers it)
"""
from __future__ import annotations

from datetime import date

from sqlalchemy import text

from app.database import sync_session
from app.models import ResearchItem
from app.services.embeddings import get_embedder
from app.services.research_data import RESEARCH_ITEMS


def _parse_date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def seed_research() -> int:
    embedder = get_embedder()

    with sync_session() as s:
        s.execute(text("DELETE FROM research_items"))
        s.commit()

        # Embed title + summary together — richer semantic signal than either alone.
        texts = [f"{item['title']}. {item['summary']}" for item in RESEARCH_ITEMS]
        vectors = embedder.embed_documents(texts)

        for item, vec in zip(RESEARCH_ITEMS, vectors):
            s.add(
                ResearchItem(
                    title=item["title"],
                    citation=item["citation"],
                    item_type=item["item_type"],
                    court=item.get("court"),
                    jurisdiction="NSW",
                    decided_date=_parse_date(item.get("decided_date")),
                    source_name=item["source_name"],
                    source_url=item["source_url"],
                    topic=item["topic"],
                    summary=item["summary"],
                    tags=item.get("tags", []),
                    embedding=vec,
                )
            )
        s.commit()

    print(f"Seeded {len(RESEARCH_ITEMS)} research items.")
    return len(RESEARCH_ITEMS)


if __name__ == "__main__":
    seed_research()
