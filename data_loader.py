"""Secure persistence and validation for documents uploaded to ExamCraft AI."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from uuid import uuid4

from config import settings


class UploadedFileLike(Protocol):
    """Minimal interface required from Streamlit's UploadedFile object."""

    name: str
    size: int

    def getvalue(self) -> bytes:
        """Return the complete uploaded file content."""


class UploadValidationError(ValueError):
    """Raised when an uploaded document fails validation."""


@dataclass(frozen=True, slots=True)
class UploadedDocument:
    """Metadata for a validated document persisted to the upload directory."""

    original_name: str
    stored_path: Path
    extension: str
    size_bytes: int


_SAFE_NAME_PATTERN = re.compile(r"[^a-zA-Z0-9._-]+")


def _normalise_extension(filename: str) -> str:
    """Return a lowercase extension without its leading period."""
    return Path(filename).suffix.lower().lstrip(".")


def _safe_stem(filename: str) -> str:
    """Create a filesystem-safe stem while retaining a useful human-readable name."""
    stem = Path(filename).stem.strip() or "document"
    safe_stem = _SAFE_NAME_PATTERN.sub("_", stem).strip("._")
    return safe_stem or "document"


def validate_uploaded_file(uploaded_file: UploadedFileLike) -> tuple[str, int]:
    """Validate an uploaded file and return its normalized extension and size."""
    filename = str(getattr(uploaded_file, "name", "")).strip()
    extension = _normalise_extension(filename)
    size_bytes = int(getattr(uploaded_file, "size", 0) or 0)

    if not filename:
        raise UploadValidationError("The uploaded file has no name.")
    if extension not in settings.supported_extensions:
        supported = ", ".join(item.upper() for item in settings.supported_extensions)
        raise UploadValidationError(f"Unsupported file type. Use: {supported}.")
    if size_bytes <= 0:
        raise UploadValidationError("The uploaded file is empty.")
    if size_bytes > settings.max_upload_size_bytes:
        limit = settings.max_upload_size_mb
        raise UploadValidationError(f"The file exceeds the {limit} MB upload limit.")

    return extension, size_bytes


def save_uploaded_file(uploaded_file: UploadedFileLike) -> UploadedDocument:
    """Validate and persist an uploaded file with a unique generated filename."""
    extension, size_bytes = validate_uploaded_file(uploaded_file)
    content = uploaded_file.getvalue()

    if len(content) != size_bytes:
        raise UploadValidationError("The uploaded file changed while it was being read.")

    settings.ensure_runtime_directories()
    stored_path = settings.upload_dir / f"{_safe_stem(uploaded_file.name)}-{uuid4().hex}.{extension}"
    stored_path.write_bytes(content)

    return UploadedDocument(
        original_name=uploaded_file.name,
        stored_path=stored_path,
        extension=extension,
        size_bytes=size_bytes,
    )
