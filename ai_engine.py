"""Gemini-powered generation service with testable response handling."""

from __future__ import annotations

import json
import re
from typing import Any, Protocol

from config import Settings, settings
from prompts import (
    GenerationRequest,
    build_answer_key_prompt,
    build_quality_check_prompt,
    build_question_generation_prompt,
)


class ChatModelLike(Protocol):
    """Minimal model interface implemented by LangChain chat models."""

    def invoke(self, prompt: str) -> Any:
        """Generate a response for a prompt."""


class AIEngineError(RuntimeError):
    """Base error for AI engine failures."""


class AIConfigurationError(AIEngineError):
    """Raised when the Gemini integration is not configured."""


class AIResponseError(AIEngineError):
    """Raised when Gemini returns an unusable response."""


_JSON_FENCE_PATTERN = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.IGNORECASE | re.DOTALL)


def _response_text(response: Any) -> str:
    """Extract text from common LangChain response shapes."""
    content = getattr(response, "content", response)
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and isinstance(item.get("text"), str):
                parts.append(item["text"])
        return "".join(parts).strip()
    return str(content).strip()


def parse_json_response(response: Any) -> dict[str, Any]:
    """Parse a JSON object from a model response, including fenced JSON."""
    text = _response_text(response)
    if not text:
        raise AIResponseError("The AI model returned an empty response.")

    fenced_match = _JSON_FENCE_PATTERN.search(text)
    candidate = fenced_match.group(1).strip() if fenced_match else text
    try:
        parsed = json.loads(candidate)
    except json.JSONDecodeError as error:
        raise AIResponseError("The AI model returned invalid JSON.") from error
    if not isinstance(parsed, dict):
        raise AIResponseError("The AI model response must be a JSON object.")
    return parsed


class AIEngine:
    """Application service for Gemini-backed paper generation workflows."""

    def __init__(self, app_settings: Settings = settings, model: ChatModelLike | None = None) -> None:
        self._settings = app_settings
        self._model = model

    @property
    def is_configured(self) -> bool:
        """Return whether a model is injected or Gemini credentials are available."""
        return self._model is not None or self._settings.has_gemini_api_key

    def _get_model(self) -> ChatModelLike:
        """Create the Gemini model only when the first AI request is made."""
        if self._model is not None:
            return self._model
        if not self._settings.has_gemini_api_key:
            raise AIConfigurationError(
                "Google API key is not configured. Add GOOGLE_API_KEY to the .env file."
            )
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
        except ImportError as error:
            raise AIConfigurationError(
                "Gemini support is unavailable. Install langchain-google-genai."
            ) from error

        self._model = ChatGoogleGenerativeAI(
            model=self._settings.gemini_model,
            google_api_key=self._settings.gemini_api_key,
            temperature=0.2,
        )
        return self._model

    def _invoke_json(self, prompt: str) -> dict[str, Any]:
        """Invoke Gemini and convert its response into a JSON object."""
        try:
            return parse_json_response(self._get_model().invoke(prompt))
        except AIEngineError:
            raise
        except Exception as error:
            raise AIResponseError("The AI request failed. Please try again.") from error

    def generate_questions(self, context: str, request: GenerationRequest) -> dict[str, Any]:
        """Generate a question paper from the supplied study context."""
        if not context.strip():
            raise AIResponseError("Study material is required before generating questions.")
        return self._invoke_json(build_question_generation_prompt(context, request))

    def generate_answer_key(self, question_paper: dict[str, Any]) -> dict[str, Any]:
        """Generate an answer key for a question paper."""
        return self._invoke_json(build_answer_key_prompt(json.dumps(question_paper, ensure_ascii=False)))

    def quality_check(self, question_paper: dict[str, Any]) -> dict[str, Any]:
        """Audit a generated question paper for quality and constraint issues."""
        return self._invoke_json(build_quality_check_prompt(json.dumps(question_paper, ensure_ascii=False)))
