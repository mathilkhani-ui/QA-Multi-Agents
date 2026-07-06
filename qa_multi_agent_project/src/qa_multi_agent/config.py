"""Configuration loading for the local QA multi-agent system."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _load_dotenv(env_path: Path) -> None:
    """Load simple KEY=VALUE pairs from .env without printing values."""
    if not env_path.exists():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


@dataclass(frozen=True)
class Settings:
    """Runtime settings. Secret values must never be logged."""

    project_root: Path
    llm_provider: str = "mock"
    model_name: str = "mock-qa-agent"
    google_api_key: str | None = None
    openai_api_key: str | None = None
    logs_dir: Path | None = None
    runs_dir: Path | None = None
    memory_path: Path | None = None

    @property
    def resolved_logs_dir(self) -> Path:
        return self.logs_dir or self.project_root / "logs"

    @property
    def resolved_runs_dir(self) -> Path:
        return self.runs_dir or self.project_root / "runs"

    @property
    def resolved_memory_path(self) -> Path:
        return self.memory_path or self.project_root / "memory" / "default_memory.json"


def load_settings(project_root: Path | None = None) -> Settings:
    """Load settings from environment and optional local .env."""
    root = project_root or PROJECT_ROOT
    _load_dotenv(root / ".env")

    provider = os.getenv("LLM_PROVIDER", "mock").strip().lower() or "mock"
    return Settings(
        project_root=root,
        llm_provider=provider,
        model_name=os.getenv("MODEL_NAME", "mock-qa-agent"),
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        openai_api_key=os.getenv("OPENAI_API_KEY"),
    )
