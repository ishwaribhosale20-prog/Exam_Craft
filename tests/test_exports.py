"""Tests for report exports and shared dashboard utilities."""

from __future__ import annotations

from pathlib import Path

from answer_generator import AnswerEntry, AnswerKey
from question_generator import QuestionPaper
from report_generator import (
    export_answer_key_docx,
    export_answer_key_pdf,
    export_question_paper_docx,
    export_question_paper_pdf,
)
from utils import build_dashboard_stats, format_file_size, format_reading_time, slugify


def _paper() -> QuestionPaper:
    return QuestionPaper(
        questions=(
            {
                "number": 1,
                "type": "Multiple Choice",
                "question": "What is a cell?",
                "options": ["A unit", "A tissue", "An organ", "A system"],
                "marks": 2,
                "difficulty": "Easy",
                "bloom_level": "Remember",
                "topic": "Cells",
            },
        ),
        total_marks=2,
        difficulty_distribution={"Easy": 1},
        marks_distribution={2: 1},
    )


def _answer_key() -> AnswerKey:
    return AnswerKey(
        answers=(
            AnswerEntry(
                number=1,
                correct_answer="A unit",
                explanation="A cell is the basic unit of life.",
                model_answer="A cell is the basic unit of life.",
                marking_points=("Defines cell",),
            ),
        ),
        covered_questions=1,
        marking_points=1,
    )


def test_all_report_formats_create_non_empty_files(tmp_path: Path) -> None:
    metadata = {"subject": "Biology", "chapter": "Cells", "total_marks": 2}
    paths = (
        export_question_paper_pdf(_paper(), metadata, tmp_path),
        export_answer_key_pdf(_answer_key(), metadata, tmp_path),
        export_question_paper_docx(_paper(), metadata, tmp_path),
        export_answer_key_docx(_answer_key(), metadata, tmp_path),
    )
    assert all(path.is_file() and path.stat().st_size > 0 for path in paths)
    assert {path.suffix for path in paths} == {".pdf", ".docx"}


def test_utility_formatters_and_dashboard_stats() -> None:
    assert format_file_size(0) == "0 B"
    assert format_file_size(1024 * 1024) == "1.0 MB"
    assert format_reading_time(0) == "Under 1 min"
    assert format_reading_time(2) == "2 mins"
    assert slugify("Unit 1: Cells!") == "unit-1-cells"

    stats = build_dashboard_stats(
        word_count=420,
        reading_minutes=3,
        generated_questions=(
            {"difficulty": "Easy", "marks": 2},
            {"difficulty": "Hard", "marks": 4},
        ),
    )
    assert stats["generated_questions"] == 2
    assert stats["total_marks"] == 6
    assert stats["difficulty_distribution"] == {"Easy": 1, "Hard": 1}
    assert stats["marks_distribution"] == {2: 1, 4: 1}
