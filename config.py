"""Application configuration and runtime settings for ExamCraft AI."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")

@dataclass(frozen=True, slots=True)
class Settings:
    """Immutable application settings loaded from environment variables."""

    project_name: str = os.getenv("PROJECT_NAME", "ExamCraft AI")
    app_version: str = os.getenv("APP_VERSION", "0.1.0")
    gemini_api_key: str = os.getenv("GOOGLE_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    supabase_url: str = os.getenv("SUPABASE_URL", "")
    supabase_key: str = os.getenv("SUPABASE_ANON_KEY", "")

    max_upload_size_mb: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "25"))
    upload_dir: Path = PROJECT_ROOT / "uploads"
    output_dir: Path = PROJECT_ROOT / "outputs"
    assets_dir: Path = PROJECT_ROOT / "assets"
    supported_extensions: tuple[str, ...] = ("pdf", "docx", "txt")
    max_upload_size_mb: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "25"))
    upload_dir: Path = PROJECT_ROOT / "uploads"
    output_dir: Path = PROJECT_ROOT / "outputs"
    assets_dir: Path = PROJECT_ROOT / "assets"
    supported_extensions: tuple[str, ...] = ("pdf", "docx", "txt")

    @property
    def max_upload_size_bytes(self) -> int:
        """Return the upload size limit in bytes for validation logic."""
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def has_gemini_api_key(self) -> bool:
        """Return whether a Gemini API key is configured."""
        return bool(self.gemini_api_key.strip())

    def ensure_runtime_directories(self) -> None:
        """Create directories required for uploads, generated files, and assets."""
        for directory in (self.upload_dir, self.output_dir, self.assets_dir):
            directory.mkdir(parents=True, exist_ok=True)


settings = Settings()
