"""PDF and DOCX export services for question papers and answer keys."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from docx import Document
from docx.shared import Inches, Pt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from answer_generator import AnswerKey
from config import settings
from question_generator import QuestionPaper


class ReportGenerationError(RuntimeError):
    """Raised when a report cannot be generated."""


def _output_path(output_dir: str | Path | None, title: str, extension: str) -> Path:
    """Create a unique output path for an exported report."""
    directory = Path(output_dir) if output_dir else settings.output_dir
    directory.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    safe_title = "".join(character if character.isalnum() else "_" for character in title).strip("_")
    return directory / f"{safe_title or 'examcraft_report'}-{stamp}.{extension}"


def _metadata_lines(metadata: dict[str, Any] | None) -> list[str]:
    """Format optional paper metadata for report headers."""
    if not metadata:
        return []
    labels = ("subject", "chapter", "grade", "duration_minutes", "total_marks")
    return [f"{label.replace('_', ' ').title()}: {metadata[label]}" for label in labels if label in metadata]


def _question_lines(question: dict[str, Any]) -> list[str]:
    """Format one question for PDF or DOCX output."""
    lines = [f"{question['number']}. {question['question']} ({question['marks']} marks)"]
    options = question.get("options", [])
    if options:
        lines.extend(f"   {chr(65 + index)}. {option}" for index, option in enumerate(options))
    return lines


def _answer_lines(answer: Any) -> list[str]:
    """Format one answer entry for PDF or DOCX output."""
    lines = [f"{answer.number}. Answer: {answer.correct_answer}", f"Explanation: {answer.explanation}"]
    lines.append(f"Model answer: {answer.model_answer}")
    lines.extend(f"Marking point: {point}" for point in answer.marking_points)
    return lines


def _build_pdf(path: Path, title: str, lines: list[str], metadata: dict[str, Any] | None) -> Path:
    """Render report lines into a readable A4 PDF."""
    styles = getSampleStyleSheet()
    document = SimpleDocTemplate(
        str(path), pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
    )
    story = [Paragraph(title, styles["Title"]), Spacer(1, 8)]
    story.extend(Paragraph(line, styles["Normal"]) for line in _metadata_lines(metadata))
    story.append(Spacer(1, 12))
    story.extend([Paragraph(line, styles["BodyText"]) for line in lines])
    document.build(story)
    return path


def _build_docx(path: Path, title: str, lines: list[str], metadata: dict[str, Any] | None) -> Path:
    """Render report lines into a styled DOCX document."""
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    document.add_heading(title, level=0)
    for line in _metadata_lines(metadata):
        paragraph = document.add_paragraph(line)
        paragraph.style = document.styles["Subtitle"]
    for line in lines:
        paragraph = document.add_paragraph(line)
        paragraph.paragraph_format.space_after = Pt(6)
    document.save(path)
    return path


def export_question_paper_pdf(
    paper: QuestionPaper, metadata: dict[str, Any] | None = None, output_dir: str | Path | None = None,
) -> Path:
    """Export a question paper as PDF."""
    path = _output_path(output_dir, "question_paper", "pdf")
    return _build_pdf(path, "ExamCraft AI - Question Paper", [line for question in paper.questions for line in _question_lines(question)], metadata)


def export_answer_key_pdf(
    answer_key: AnswerKey, metadata: dict[str, Any] | None = None, output_dir: str | Path | None = None,
) -> Path:
    """Export an answer key as PDF."""
    path = _output_path(output_dir, "answer_key", "pdf")
    return _build_pdf(path, "ExamCraft AI - Answer Key", [line for answer in answer_key.answers for line in _answer_lines(answer)], metadata)


def export_question_paper_docx(
    paper: QuestionPaper, metadata: dict[str, Any] | None = None, output_dir: str | Path | None = None,
) -> Path:
    """Export a question paper as DOCX."""
    path = _output_path(output_dir, "question_paper", "docx")
    return _build_docx(path, "ExamCraft AI - Question Paper", [line for question in paper.questions for line in _question_lines(question)], metadata)


def export_answer_key_docx(
    answer_key: AnswerKey, metadata: dict[str, Any] | None = None, output_dir: str | Path | None = None,
) -> Path:
    """Export an answer key as DOCX."""
    path = _output_path(output_dir, "answer_key", "docx")
    return _build_docx(path, "ExamCraft AI - Answer Key", [line for answer in answer_key.answers for line in _answer_lines(answer)], metadata)
