"""LLM interface + ClaudeLLM (default) and OllamaLLM (fully-local stub).

The LLM is used for exactly two things, both swappable via LLM_PROVIDER:
  1. synthesize()      — grounded answer from retrieved sources (strict prompt).
  2. suggest_metadata() — summary/type/parties/tags for a document (human must
     verify before it is trusted).

The grounding system prompt below is verbatim from spec §8 and must NOT be
softened: no outside knowledge, [S#] citations, and an exact "no answer" string.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Protocol

from app.config import settings

# The one exact string returned when retrieval is insufficient (spec §8, rule 3).
NO_ANSWER_TEXT = (
    "No sufficiently relevant material was found in the matters you can access."
)

GROUNDING_SYSTEM_PROMPT = f"""You are CounselOS, a retrieval assistant for a law firm. Answer the lawyer's question USING ONLY the numbered source excerpts provided below. Follow these rules exactly:
1. Use no outside knowledge. Do not invent facts, parties, dates, holdings, or legal conclusions.
2. Every factual sentence must cite the excerpt(s) it draws from using [S#] markers.
3. If the excerpts do not contain enough information to answer, reply EXACTLY:
   "{NO_ANSWER_TEXT}" — and nothing else.
4. Do not claim an argument "succeeded" or "won" unless an excerpt explicitly states the outcome.
5. Be concise; quote key contractual or judicial language where useful."""


METADATA_SYSTEM_PROMPT = """You extract bibliographic metadata for a legal document management system. Using ONLY the provided document text, respond with a single JSON object and nothing else, with keys:
  "summary": a 1-3 sentence factual summary (no speculation),
  "doc_type": a short type label (e.g. "lease agreement", "court judgment", "letter of advice"),
  "parties": array of party names explicitly named in the text,
  "tags": array of 3-6 short topical tags.
Do not invent parties or facts not present in the text."""

# The exact string returned when a new-case description has no grounded
# precedent to report — same "never guess" discipline as search.
NO_INSIGHT_TEXT = (
    "No sufficiently relevant firm precedent or legal research was found for "
    "this matter description."
)

CASE_INTELLIGENCE_SYSTEM_PROMPT = f"""You are CounselOS Case Intelligence, an internal research assistant for a law firm. You are given a description of a new or incoming matter, together with numbered excerpts from (a) the firm's own past matters, marked [M#], and (b) an external legal research library of case law and legislation, marked [R#]. Using ONLY the information in these excerpts, write a concise case intelligence brief with three short sections:

1. Relevant firm precedent — which past matters are similar and why, citing [M#].
2. Applicable law — which research items are relevant and why, citing [R#].
3. Observations — factual patterns visible ONLY in the material provided (e.g. how similar past matters proceeded).

Follow these rules exactly:
1. Use no outside knowledge. Do not invent facts, parties, dates, holdings, or legal conclusions.
2. Every factual sentence must cite the excerpt(s) it draws from using [M#] or [R#] markers.
3. Do NOT predict, guarantee, or imply a likely outcome for the new matter. This is research assistance, not legal advice or a forecast — say so if the user's description implies they want a prediction.
4. If the excerpts do not contain enough information to write a useful brief, reply EXACTLY:
   "{NO_INSIGHT_TEXT}" — and nothing else.
5. Be concise and use plain, professional language a lawyer would recognise."""


@dataclass
class Source:
    marker: str  # 'S1'
    filename: str
    page_start: int | None
    page_end: int | None
    content: str


def build_sources_block(sources: list[Source]) -> str:
    lines = []
    for s in sources:
        pages = ""
        if s.page_start is not None:
            pages = (
                f", p.{s.page_start}"
                if s.page_start == s.page_end or s.page_end is None
                else f", p.{s.page_start}-{s.page_end}"
            )
        lines.append(f"[{s.marker}] (Document: {s.filename}{pages})\n{s.content}")
    return "\n\n".join(lines)


def build_user_prompt(query_text: str, sources: list[Source]) -> str:
    return (
        "SOURCES:\n"
        f"{build_sources_block(sources)}\n\n"
        f"QUESTION: {query_text}"
    )


@dataclass
class MatterSource:
    marker: str  # 'M1'
    matter_title: str
    filename: str
    page_start: int | None
    page_end: int | None
    content: str


@dataclass
class ResearchSource:
    marker: str  # 'R1'
    title: str
    citation: str
    summary: str


def build_case_intelligence_prompt(
    description: str, matters: list[MatterSource], research: list[ResearchSource]
) -> str:
    lines = ["FIRM PRECEDENT:"]
    for m in matters:
        pages = ""
        if m.page_start is not None:
            pages = (
                f", p.{m.page_start}"
                if m.page_start == m.page_end or m.page_end is None
                else f", p.{m.page_start}-{m.page_end}"
            )
        lines.append(
            f"[{m.marker}] (Matter: {m.matter_title} — Document: {m.filename}{pages})\n{m.content}"
        )
    lines.append("\nLEGAL RESEARCH:")
    for r in research:
        lines.append(f"[{r.marker}] {r.title} ({r.citation})\n{r.summary}")
    lines.append(f"\nNEW MATTER DESCRIPTION: {description}")
    return "\n\n".join(lines)


class LLM(Protocol):
    def synthesize(self, query_text: str, sources: list[Source]) -> str: ...
    def suggest_metadata(self, document_text: str) -> dict: ...
    def synthesize_case_intelligence(
        self, description: str, matters: list[MatterSource], research: list[ResearchSource]
    ) -> str: ...


class ClaudeLLM:
    def __init__(self) -> None:
        import anthropic

        if not settings.anthropic_api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Set it, or switch LLM_PROVIDER=ollama."
            )
        self._client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self._model = settings.anthropic_model

    def synthesize(self, query_text: str, sources: list[Source]) -> str:
        msg = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            system=GROUNDING_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": build_user_prompt(query_text, sources)}],
        )
        return "".join(
            block.text for block in msg.content if block.type == "text"
        ).strip()

    def suggest_metadata(self, document_text: str) -> dict:
        # Cap the text we send; the first pages carry the identifying metadata.
        excerpt = document_text[:12000]
        msg = self._client.messages.create(
            model=self._model,
            max_tokens=512,
            system=METADATA_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": excerpt}],
        )
        text = "".join(b.text for b in msg.content if b.type == "text")
        return _parse_metadata_json(text)

    def synthesize_case_intelligence(
        self, description: str, matters: list[MatterSource], research: list[ResearchSource]
    ) -> str:
        msg = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            system=CASE_INTELLIGENCE_SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": build_case_intelligence_prompt(description, matters, research),
                }
            ],
        )
        return "".join(
            block.text for block in msg.content if block.type == "text"
        ).strip()


class OllamaLLM:
    """Fully-local LLM via Ollama's HTTP API. Stub kept dependency-light using
    httpx; verify your local model is pulled (`ollama pull <model>`)."""

    def __init__(self) -> None:
        self._base = settings.ollama_base_url.rstrip("/")
        self._model = settings.ollama_model

    def _chat(self, system: str, user: str, *, fmt_json: bool = False) -> str:
        import httpx

        payload = {
            "model": self._model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        if fmt_json:
            payload["format"] = "json"
        resp = httpx.post(f"{self._base}/api/chat", json=payload, timeout=120)
        resp.raise_for_status()
        return resp.json()["message"]["content"].strip()

    def synthesize(self, query_text: str, sources: list[Source]) -> str:
        return self._chat(
            GROUNDING_SYSTEM_PROMPT, build_user_prompt(query_text, sources)
        )

    def suggest_metadata(self, document_text: str) -> dict:
        text = self._chat(
            METADATA_SYSTEM_PROMPT, document_text[:12000], fmt_json=True
        )
        return _parse_metadata_json(text)

    def synthesize_case_intelligence(
        self, description: str, matters: list[MatterSource], research: list[ResearchSource]
    ) -> str:
        return self._chat(
            CASE_INTELLIGENCE_SYSTEM_PROMPT,
            build_case_intelligence_prompt(description, matters, research),
        )


def _parse_metadata_json(text: str) -> dict:
    """Best-effort JSON extraction; never raises — metadata is non-critical and
    a lawyer must verify it regardless."""
    text = text.strip()
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end != -1 and end > start:
        text = text[start : end + 1]
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {"summary": None, "doc_type": None, "parties": [], "tags": []}
    return {
        "summary": data.get("summary"),
        "doc_type": data.get("doc_type"),
        "parties": data.get("parties") or [],
        "tags": data.get("tags") or [],
    }


def get_llm() -> LLM:
    provider = settings.llm_provider.lower()
    if provider == "anthropic":
        return ClaudeLLM()
    if provider == "ollama":
        return OllamaLLM()
    raise ValueError(f"Unknown LLM_PROVIDER: {settings.llm_provider}")
