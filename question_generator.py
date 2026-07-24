"""Question-paper orchestration, normalization, and local quality checks."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Any

from ai_engine import AIEngine
from prompts import BLOOM_LEVELS, DIFFICULTY_LEVELS, QUESTION_TYPES, GenerationRequest


class QuestionGenerationError(ValueError):
    """Raised when paper settings or model output are invalid."""


@dataclass(frozen=True, slots=True)
class QuestionPaper:
    """Validated question paper ready for answer generation or export."""

    questions: tuple[dict[str, Any], ...]
    total_marks: int
    difficulty_distribution: dict[str, int]
    marks_distribution: dict[int, int]


def validate_request(request: GenerationRequest) -> None:
    """Validate user-selected paper settings before making an AI request."""
    if not request.question_types or any(item not in QUESTION_TYPES for item in request.question_types):
        raise QuestionGenerationError("Select at least one supported question type.")
    if request.question_count < 1:
        raise QuestionGenerationError("Question count must be at least 1.")
    if request.marks_per_question < 1:
        raise QuestionGenerationError("Marks per question must be at least 1.")
    if request.total_marks != request.question_count * request.marks_per_question:
        raise QuestionGenerationError("Total marks must equal question count multiplied by marks per question.")
    if request.duration_minutes < 1:
        raise QuestionGenerationError("Exam duration must be at least 1 minute.")
    if not request.subject.strip() or not request.chapter.strip() or not request.grade.strip():
        raise QuestionGenerationError("Subject, chapter, and grade/class are required.")
    if request.difficulty not in DIFFICULTY_LEVELS:
        raise QuestionGenerationError("Select a supported difficulty level.")
    if not request.bloom_levels or any(item not in BLOOM_LEVELS for item in request.bloom_levels):
        raise QuestionGenerationError("Select at least one supported Bloom's Taxonomy level.")
    if not request.language.strip():
        raise QuestionGenerationError("Language is required.")


def _question_key(question: str) -> str:
    """Create a comparison key for duplicate-question detection."""
    return re.sub(r"[^a-z0-9]+", " ", question.lower()).strip()


def _normalize_question(raw: Any, number: int, request: GenerationRequest) -> dict[str, Any]:
    """Normalize one model question and apply trusted paper-level marks."""
    if not isinstance(raw, dict):
        raise QuestionGenerationError(f"Question {number} is not an object.")
    text = str(raw.get("question", "")).strip()
    if not text:
        raise QuestionGenerationError(f"Question {number} has no text.")
    question_type = str(raw.get("type", "")).strip() or request.question_types[0]
    difficulty = str(raw.get("difficulty", "Medium")).strip().title()
    bloom_level = str(raw.get("bloom_level", "Understand")).strip().title()
    if question_type not in QUESTION_TYPES:
        raise QuestionGenerationError(f"Question {number} has an unsupported type.")
    if difficulty not in DIFFICULTY_LEVELS[:3]:
        difficulty = "Medium"
    if bloom_level not in BLOOM_LEVELS:
        bloom_level = "Understand"

    normalized: dict[str, Any] = {
        "number": number,
        "type": question_type,
        "question": text,
        "marks": request.marks_per_question,
        "difficulty": difficulty,
        "bloom_level": bloom_level,
        "topic": str(raw.get("topic", "")).strip() or "General",
    }
    if question_type == "Multiple Choice":
        options = raw.get("options", [])
        if not isinstance(options, list) or len(options) != 4 or not all(str(item).strip() for item in options):
            raise QuestionGenerationError(f"MCQ {number} must contain exactly four non-empty options.")
        normalized["options"] = [str(item).strip() for item in options]
    return normalized


def normalize_question_paper(payload: dict[str, Any], request: GenerationRequest) -> QuestionPaper:
    """Validate and normalize the question list returned by the AI engine."""
    raw_questions = payload.get("questions")
    if not isinstance(raw_questions, list):
        raise QuestionGenerationError("The AI response does not contain a question list.")
    if len(raw_questions) != request.question_count:
        raise QuestionGenerationError(
            f"The AI returned {len(raw_questions)} questions; expected {request.question_count}."
        )

    questions = tuple(
        _normalize_question(raw_question, number, request)
        for number, raw_question in enumerate(raw_questions, start=1)
    )
    question_keys = [_question_key(item["question"]) for item in questions]
    duplicates = [key for key, count in Counter(question_keys).items() if count > 1]
    if duplicates:
        raise QuestionGenerationError("The AI returned duplicate questions.")

    difficulty_distribution = dict(Counter(item["difficulty"] for item in questions))
    marks_distribution = dict(Counter(item["marks"] for item in questions))
    return QuestionPaper(
        questions=questions,
        total_marks=sum(item["marks"] for item in questions),
        difficulty_distribution=difficulty_distribution,
        marks_distribution=marks_distribution,
    )


def generate_question_paper(
    context: str,
    request: GenerationRequest,
    engine: AIEngine | None = None,
) -> QuestionPaper:
    """Validate settings, invoke the AI engine, and return a validated paper."""
    validate_request(request)
    if not context.strip():
        raise QuestionGenerationError("Study material is required before generating a paper.")
    active_engine = engine or AIEngine()
    payload = active_engine.generate_questions(context, request)
    return normalize_question_paper(payload, request)
