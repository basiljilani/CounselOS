"""Token-aware chunking that carries page provenance.

Each page's text is tokenized independently (tiktoken cl100k_base), then a
sliding window of CHUNK_TOKENS with CHUNK_OVERLAP is passed over the document's
token stream. Every token remembers its source page, so each chunk records the
page_start/page_end it spans — that's what makes citations point at real pages.

Chunks never cross documents: a chunker instance processes exactly one parsed
document at a time.
"""
from __future__ import annotations

from dataclasses import dataclass

import tiktoken

from app.config import settings
from app.services.parsing import ParsedDocument

_enc = tiktoken.get_encoding("cl100k_base")


@dataclass
class TextChunk:
    chunk_index: int
    content: str
    page_start: int
    page_end: int
    token_count: int


def chunk_document(
    parsed: ParsedDocument,
    *,
    chunk_tokens: int | None = None,
    overlap: int | None = None,
) -> list[TextChunk]:
    chunk_tokens = chunk_tokens or settings.chunk_tokens
    overlap = overlap or settings.chunk_overlap
    stride = max(1, chunk_tokens - overlap)

    # Flatten into a token stream that remembers each token's page.
    token_ids: list[int] = []
    token_pages: list[int] = []
    for page in parsed.pages:
        text = (page.text or "").strip()
        if not text:
            continue
        ids = _enc.encode(text)
        token_ids.extend(ids)
        token_pages.extend([page.page_number] * len(ids))

    chunks: list[TextChunk] = []
    if not token_ids:
        return chunks

    idx = 0
    start = 0
    n = len(token_ids)
    while start < n:
        end = min(start + chunk_tokens, n)
        window_ids = token_ids[start:end]
        content = _enc.decode(window_ids).strip()
        if content:
            chunks.append(
                TextChunk(
                    chunk_index=idx,
                    content=content,
                    page_start=token_pages[start],
                    page_end=token_pages[end - 1],
                    token_count=len(window_ids),
                )
            )
            idx += 1
        if end == n:
            break
        start += stride

    return chunks
