"""Shared logging, formatting, and dashboard utilities."""

from __future__ import annotations

import logging
import re
from collections.abc import Iterable
from typing import Any


_LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def configure_logging(level: int = logging.INFO) -> None:
    """Configure application-wide logging once without duplicating handlers."""
    root_logger = logging.getLogger()
    if not root_logger.handlers:
        logging.basicConfig(level=level, format=_LOG_FORMAT)
    else:
        root_logger.setLevel(level)


def get_logger(name: str) -> logging.Logger:
    """Return a named application logger."""
    return logging.getLogger(name)


def format_file_size(size_bytes: int) -> str:
    """Format a byte count using a compact human-readable unit."""
    if size_bytes < 0:
        raise ValueError("File size cannot be negative.")
    size = float(size_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{size:.1f} GB"


def format_reading_time(minutes: int) -> str:
    """Format an estimated reading duration for dashboard display."""
    if minutes < 0:
        raise ValueError("Reading time cannot be negative.")
    if minutes == 0:
        return "Under 1 min"
    if minutes == 1:
        return "1 min"
    return f"{minutes} mins"


def slugify(value: str, fallback: str = "document") -> str:
    """Create a concise lowercase label suitable for filenames and IDs."""
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return slug or fallback


def build_dashboard_stats(
    *,
    word_count: int,
    reading_minutes: int,
    generated_questions: Iterable[dict[str, Any]] = (),
) -> dict[str, Any]:
    """Aggregate document and generated-paper metrics for the dashboard."""
    questions = list(generated_questions)
    difficulty_distribution: dict[str, int] = {}
    marks_distribution: dict[int, int] = {}
    for question in questions:
        difficulty = str(question.get("difficulty", "Unknown"))
        marks = int(question.get("marks", 0))
        difficulty_distribution[difficulty] = difficulty_distribution.get(difficulty, 0) + 1
        marks_distribution[marks] = marks_distribution.get(marks, 0) + 1

    return {
        "word_count": word_count,
        "reading_time": format_reading_time(reading_minutes),
        "generated_questions": len(questions),
        "total_marks": sum(int(question.get("marks", 0)) for question in questions),
        "difficulty_distribution": difficulty_distribution,
        "marks_distribution": marks_distribution,
    }
