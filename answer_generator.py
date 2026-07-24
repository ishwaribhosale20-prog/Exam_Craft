"""Answer-key orchestration and validation for generated question papers."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from ai_engine import AIEngine
from question_generator import QuestionGenerationError, QuestionPaper


class AnswerGenerationError(ValueError):
    """Raised when an AI answer key cannot be validated."""


@dataclass(frozen=True, slots=True)
class AnswerEntry:
    """Validated answer and marking guidance for one question."""

    number: int
    correct_answer: str
    explanation: str
    model_answer: str
    marking_points: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class AnswerKey:
    """Complete validated answer key for a question paper."""

    answers: tuple[AnswerEntry, ...]
    covered_questions: int
    marking_points: int


def _paper_payload(question_paper: QuestionPaper | dict[str, Any]) -> dict[str, Any]:
    """Convert supported paper representations to the engine payload shape."""
    if isinstance(question_paper, QuestionPaper):
        return {"questions": list(question_paper.questions), "total_marks": question_paper.total_marks}
    if isinstance(question_paper, dict):
        questions = question_paper.get("questions")
        if isinstance(questions, list):
            return question_paper
    raise AnswerGenerationError("A valid question paper is required.")


def _normalize_entry(raw: Any, expected_number: int) -> AnswerEntry:
    """Validate and normalize one answer entry."""
    if not isinstance(raw, dict):
        raise AnswerGenerationError(f"Answer {expected_number} is not an object.")
    try:
        number = int(raw.get("number", expected_number))
    except (TypeError, ValueError) as error:
        raise AnswerGenerationError(f"Answer {expected_number} has an invalid number.") from error
    if number != expected_number:
        raise AnswerGenerationError("Answer numbers must match the question order.")

    correct_answer = str(raw.get("correct_answer", "")).strip()
    explanation = str(raw.get("explanation", "")).strip()
    model_answer = str(raw.get("model_answer", "")).strip()

# Only correct_answer is mandatory
    if not correct_answer:
        raise AnswerGenerationError(
            f"Answer {number} is missing the correct answer."
        )

# Fill missing optional fields
    if not explanation:
        explanation = "Explanation not provided by AI."

    if not model_answer:
        model_answer = correct_answer

    marking_points = raw.get("marking_points", [])

    if not isinstance(marking_points, list):
        marking_points = []

    points = tuple(
        str(point).strip()
        for point in marking_points
        if str(point).strip()
    )

    if not points:
        points = ("Award marks for a correct and relevant answer.",)

    return AnswerEntry(
        number=number,
        correct_answer=correct_answer,
        explanation=explanation,
        model_answer=model_answer,
        marking_points=points,
    )


def normalize_answer_key(payload: dict[str, Any], question_count: int) -> AnswerKey:
    """Validate and normalize the answer list returned by the AI engine."""
    answers = payload.get("answers")
    if not isinstance(answers, list):
        raise AnswerGenerationError("The AI response does not contain an answer list.")
    if len(answers) != question_count:
        raise AnswerGenerationError(
            f"The AI returned {len(answers)} answers; expected {question_count}."
        )
    normalized = []

    for number, answer in enumerate(answers, start=1):
        entry = _normalize_entry(answer, number)
        print(f"Question {number} ->", entry)
        normalized.append(entry)

    normalized = tuple(normalized)
    return AnswerKey(
        answers=normalized,
        covered_questions=len(normalized),
        marking_points=sum(len(answer.marking_points) for answer in normalized),
    )


def generate_answer_key(
    question_paper: QuestionPaper | dict[str, Any],
    engine: AIEngine | None = None,
) -> AnswerKey:
    """Generate and validate an answer key for a question paper."""
    paper_payload = _paper_payload(question_paper)
    active_engine = engine or AIEngine()
    payload = active_engine.generate_answer_key(paper_payload)
    questions = paper_payload["questions"]
    return normalize_answer_key(payload, len(questions))
