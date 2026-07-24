"""Focused deterministic tests for ExamCraft AI core services."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from docx import Document
from reportlab.pdfgen.canvas import Canvas

from ai_engine import AIResponseError, parse_json_response
from answer_generator import AnswerGenerationError, normalize_answer_key
from data_loader import UploadValidationError, save_uploaded_file
from document_processor import process_document
from prompts import GenerationRequest, build_question_generation_prompt
from question_generator import QuestionGenerationError, normalize_question_paper, validate_request


class FakeUpload:
    """Small test double matching Streamlit's uploaded-file interface."""

    def __init__(self, name: str, content: bytes) -> None:
        self.name = name
        self._content = content
        self.size = len(content)

    def getvalue(self) -> bytes:
        return self._content


def _request() -> GenerationRequest:
    return GenerationRequest(
        question_types=("Multiple Choice", "Short Answer"),
        question_count=2,
        marks_per_question=5,
        total_marks=10,
        duration_minutes=30,
        subject="Biology",
        chapter="Cells",
        grade="9",
        difficulty="Mixed",
        bloom_levels=("Understand", "Apply"),
    )


def test_upload_rejects_unsupported_extension() -> None:
    with pytest.raises(UploadValidationError, match="Unsupported file type"):
        save_uploaded_file(FakeUpload("notes.exe", b"invalid"))


def test_upload_persists_safe_unique_file(tmp_path: Path) -> None:
    document = save_uploaded_file(FakeUpload("Unit 1: Cells!.txt", b"cell biology"))
    assert document.stored_path.exists()
    assert document.stored_path.read_bytes() == b"cell biology"
    assert document.stored_path.suffix == ".txt"
    document.stored_path.unlink(missing_ok=True)


def test_document_processor_supports_pdf_docx_and_txt(tmp_path: Path) -> None:
    txt = tmp_path / "lesson.txt"
    txt.write_text("Cells are units of life.\n\nBiology studies living systems.", encoding="utf-8")

    docx = tmp_path / "lesson.docx"
    document = Document()
    document.add_paragraph("Cells are units of life.")
    document.add_paragraph("Biology studies living systems.")
    document.save(docx)

    pdf = tmp_path / "lesson.pdf"
    canvas = Canvas(str(pdf))
    canvas.drawString(72, 720, "Cells are units of life.")
    canvas.save()

    results = [process_document(path) for path in (txt, docx, pdf)]
    assert all(result.stats.word_count > 0 for result in results)
    assert results[2].stats.page_count == 1


def test_prompt_contains_context_and_settings() -> None:
    prompt = build_question_generation_prompt("Cells are units of life.", _request())
    assert "exactly 2" in prompt
    assert "Biology" in prompt
    assert "Cells are units of life" in prompt
    assert '"questions"' in prompt


def test_json_parser_accepts_fenced_json_and_rejects_invalid_json() -> None:
    assert parse_json_response("```json\n{\"passed\": true}\n```")["passed"] is True
    with pytest.raises(AIResponseError, match="invalid JSON"):
        parse_json_response("not json")


def test_question_paper_normalization_enforces_marks_and_mcq_options() -> None:
    payload = {
        "questions": [
            {"type": "Multiple Choice", "question": "What is a cell?", "options": ["A", "B", "C", "D"]},
            {"type": "Short Answer", "question": "Explain cell function."},
        ]
    }
    paper = normalize_question_paper(payload, _request())
    assert paper.total_marks == 10
    assert paper.questions[0]["marks"] == 5

    duplicate_request = replace(_request(), question_types=("Short Answer",))
    with pytest.raises(QuestionGenerationError, match="duplicate"):
        normalize_question_paper({"questions": [{"question": "Same"}, {"question": "Same"}]}, duplicate_request)


def test_request_validation_rejects_inconsistent_total_marks() -> None:
    invalid = replace(_request(), total_marks=9)
    with pytest.raises(QuestionGenerationError, match="Total marks"):
        validate_request(invalid)


def test_answer_key_normalization_requires_complete_coverage() -> None:
    payload = {
        "answers": [
            {"number": 1, "correct_answer": "A", "explanation": "Reason", "model_answer": "Answer", "marking_points": ["Point"]},
            {"number": 2, "correct_answer": "B", "explanation": "Reason", "model_answer": "Answer", "marking_points": ["Point"]},
        ]
    }
    answer_key = normalize_answer_key(payload, question_count=2)
    assert answer_key.covered_questions == 2
    with pytest.raises(AnswerGenerationError, match="expected 2"):
        normalize_answer_key({"answers": []}, question_count=2)
