"""Text extraction and document statistics for uploaded study material."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import fitz
from docx import Document


class DocumentProcessingError(RuntimeError):
    """Raised when a supported document cannot be read or parsed."""


@dataclass(frozen=True, slots=True)
class DocumentStats:
    """Basic statistics derived from extracted document text."""

    page_count: int
    word_count: int
    character_count: int
    paragraph_count: int
    estimated_reading_minutes: int


@dataclass(frozen=True, slots=True)
class ProcessedDocument:
    """Extracted document content and its derived statistics."""

    source_path: Path
    file_type: str
    text: str
    stats: DocumentStats


def _normalise_text(text: str) -> str:
    """Collapse noisy whitespace while retaining paragraph boundaries."""
    paragraphs = [
        re.sub(r"[ \t]+", " ", paragraph).strip()
        for paragraph in re.split(r"\n\s*\n", text)
    ]
    return "\n\n".join(paragraph for paragraph in paragraphs if paragraph)


def _extract_pdf(path: Path) -> tuple[str, int]:
    """Extract text from every page of a PDF."""
    try:
        with fitz.open(path) as document:
            pages = [page.get_text("text") for page in document]
            return "\n\n".join(pages), len(document)
    except (OSError, RuntimeError, ValueError) as error:
        raise DocumentProcessingError(f"Unable to read PDF: {path.name}") from error


def _extract_docx(path: Path) -> tuple[str, int]:
    """Extract paragraphs and table cells from a DOCX file."""
    try:
        document = Document(path)
        paragraphs = [paragraph.text for paragraph in document.paragraphs]
        table_text = [
            cell.text
            for table in document.tables
            for row in table.rows
            for cell in row.cells
        ]
        return "\n\n".join(paragraphs + table_text), max(1, len(document.paragraphs))
    except (OSError, ValueError, TypeError) as error:
        raise DocumentProcessingError(f"Unable to read DOCX: {path.name}") from error


def _extract_txt(path: Path) -> tuple[str, int]:
    """Read plain text using a tolerant UTF-8 decoding strategy."""
    try:
        return path.read_text(encoding="utf-8-sig", errors="replace"), 1
    except OSError as error:
        raise DocumentProcessingError(f"Unable to read TXT: {path.name}") from error


def _build_stats(text: str, page_count: int) -> DocumentStats:
    """Calculate dashboard-friendly metrics from normalized text."""
    words = re.findall(r"\b\w+(?:['-]\w+)*\b", text, flags=re.UNICODE)
    paragraphs = [paragraph for paragraph in text.split("\n\n") if paragraph]
    reading_minutes = max(1, (len(words) + 199) // 200) if words else 0
    return DocumentStats(
        page_count=page_count,
        word_count=len(words),
        character_count=len(text),
        paragraph_count=len(paragraphs),
        estimated_reading_minutes=reading_minutes,
    )


def process_document(path: str | Path) -> ProcessedDocument:
    """Extract and normalize content from a PDF, DOCX, or TXT path."""
    source_path = Path(path)
    if not source_path.is_file():
        raise DocumentProcessingError(f"Document does not exist: {source_path}")

    extension = source_path.suffix.lower().lstrip(".")
    extractors = {"pdf": _extract_pdf, "docx": _extract_docx, "txt": _extract_txt}
    extractor = extractors.get(extension)
    if extractor is None:
        raise DocumentProcessingError(f"Unsupported document type: {extension or 'unknown'}")

    raw_text, page_count = extractor(source_path)
    text = _normalise_text(raw_text)
    if not text:
        raise DocumentProcessingError(f"No readable text found in {source_path.name}")

    return ProcessedDocument(
        source_path=source_path,
        file_type=extension,
        text=text,
        stats=_build_stats(text, page_count),
    )
