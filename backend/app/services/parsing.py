"""Parser interface + local implementations (PyMuPDF for PDF, python-docx for
DOCX). Cloud OCR / LlamaParse would implement the same interface later.

Output is a list of pages so downstream chunking can carry page_start/page_end.
DOCX has no intrinsic pages; we emit a single logical page (page 1).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class Page:
    page_number: int  # 1-based
    text: str


@dataclass
class ParsedDocument:
    pages: list[Page]

    @property
    def page_count(self) -> int:
        return len(self.pages)


class Parser(Protocol):
    def supports(self, mime_type: str, filename: str) -> bool: ...
    def parse(self, path: str) -> ParsedDocument: ...


class PdfParser:
    def supports(self, mime_type: str, filename: str) -> bool:
        return mime_type == "application/pdf" or filename.lower().endswith(".pdf")

    def parse(self, path: str) -> ParsedDocument:
        import fitz  # PyMuPDF

        pages: list[Page] = []
        with fitz.open(path) as doc:
            for i, page in enumerate(doc, start=1):
                pages.append(Page(page_number=i, text=page.get_text("text")))
        return ParsedDocument(pages=pages)


class DocxParser:
    DOCX_MIME = (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )

    def supports(self, mime_type: str, filename: str) -> bool:
        return mime_type == self.DOCX_MIME or filename.lower().endswith(".docx")

    def parse(self, path: str) -> ParsedDocument:
        import docx

        document = docx.Document(path)
        text = "\n".join(p.text for p in document.paragraphs)
        return ParsedDocument(pages=[Page(page_number=1, text=text)])


class CompositeParser:
    """Dispatches to the first registered parser that supports the file."""

    def __init__(self, parsers: list[Parser] | None = None) -> None:
        self.parsers = parsers or [PdfParser(), DocxParser()]

    def supports(self, mime_type: str, filename: str) -> bool:
        return any(p.supports(mime_type, filename) for p in self.parsers)

    def parse_file(self, path: str, mime_type: str, filename: str) -> ParsedDocument:
        for p in self.parsers:
            if p.supports(mime_type, filename):
                return p.parse(path)
        raise ValueError(f"Unsupported document type: {mime_type} ({filename})")


def get_parser() -> CompositeParser:
    return CompositeParser()
