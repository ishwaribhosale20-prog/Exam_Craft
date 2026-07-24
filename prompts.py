"""Prompt templates and output contracts for ExamCraft AI."""

from __future__ import annotations

from dataclasses import dataclass
from textwrap import dedent


QUESTION_TYPES: tuple[str, ...] = (
    "Multiple Choice",
    "Fill in the Blanks",
    "True/False",
    "Very Short Answer",
    "Short Answer",
    "Long Answer",
    "Case Study",
    "HOTS",
)

DIFFICULTY_LEVELS: tuple[str, ...] = ("Easy", "Medium", "Hard", "Mixed")

BLOOM_LEVELS: tuple[str, ...] = (
    "Remember",
    "Understand",
    "Apply",
    "Analyze",
    "Evaluate",
    "Create",
)


@dataclass(frozen=True, slots=True)
class GenerationRequest:
    """User-selected constraints for one question-paper generation run."""

    question_types: tuple[str, ...]
    question_count: int
    marks_per_question: int
    total_marks: int
    duration_minutes: int
    subject: str
    chapter: str
    grade: str
    difficulty: str
    bloom_levels: tuple[str, ...]
    language: str = "English"


def _format_list(values: tuple[str, ...]) -> str:
    """Format a tuple for inclusion in a readable model instruction."""
    return ", ".join(values) if values else "None specified"


def build_question_generation_prompt(context: str, request: GenerationRequest) -> str:
    """Build a strict JSON generation prompt grounded only in supplied context."""
    return dedent(
        f"""
        You are ExamCraft AI, an expert assessment designer.

        Generate exactly {request.question_count} original examination questions using
        only the study material in CONTEXT. Do not invent facts or rely on outside knowledge.

        PAPER SETTINGS
        - Subject: {request.subject}
        - Chapter: {request.chapter}
        - Grade/Class: {request.grade}
        - Language: {request.language}
        - Question types: {_format_list(request.question_types)}
        - Difficulty: {request.difficulty}
        - Bloom levels: {_format_list(request.bloom_levels)}
        - Marks per question: {request.marks_per_question}
        - Total marks: {request.total_marks}
        - Duration: {request.duration_minutes} minutes

        QUALITY RULES
        - Return no duplicate questions or repeated concepts.
        - Balance difficulty and Bloom levels across the requested paper.
        - Use clear, age-appropriate grammar.
        - Every question must have exactly {request.marks_per_question} marks.
        - MCQs must contain exactly four options and one correct option.
        - Do not include answers, explanations, or content outside the JSON response.

        OUTPUT JSON SCHEMA
        {{
          "questions": [
            {{
              "number": 1,
              "type": "Multiple Choice",
              "question": "...",
              "options": ["...", "...", "...", "..."],
              "marks": {request.marks_per_question},
              "difficulty": "Medium",
              "bloom_level": "Understand",
              "topic": "..."
            }}
          ]
        }}

        CONTEXT
        ---
        {context}
        ---
        """
    ).strip()


def build_answer_key_prompt(question_paper_json: str) -> str:
    """Build a prompt for answer keys and concise marking guidance."""
    return dedent(
        f"""
        You are an expert examination evaluator.
        Create an answer key for the question paper below.

        Return only valid JSON matching this schema:
        {{
          "answers": [
            {{
              "number": 1,
              "correct_answer": "...",
              "explanation": "Brief explanation grounded in the study material.",
              "model_answer": "A complete answer suitable for marking.",
              "marking_points": ["...", "..."]
            }}
          ]
        }}

        Rules:
        - Preserve question numbers and order exactly.
        - Do not add answers for missing questions.
        - Keep explanations concise and factually grounded.
        - For subjective questions, provide key marking points rather than one rigid phrase.

        QUESTION PAPER JSON
        ---
        {question_paper_json}
        ---
        """
    ).strip()


def build_quality_check_prompt(question_paper_json: str) -> str:
    """Build a prompt for duplicate, coverage, and constraint validation."""
    return dedent(
        f"""
        Audit this generated question paper as a strict quality reviewer.
        Return only valid JSON:
        {{
          "passed": true,
          "duplicate_question_numbers": [],
          "repeated_concepts": [],
          "grammar_issues": [],
          "difficulty_distribution": {{"Easy": 0, "Medium": 0, "Hard": 0}},
          "marks_total": 0,
          "issues": [],
          "recommendations": []
        }}

        Check for duplicate wording, repeated concepts, grammar problems, invalid marks,
        unbalanced difficulty, invalid Bloom levels, incomplete MCQ options, and totals that
        do not match the paper. Be specific about question numbers when reporting issues.

        QUESTION PAPER JSON
        ---
        {question_paper_json}
        ---
        """
    ).strip()
