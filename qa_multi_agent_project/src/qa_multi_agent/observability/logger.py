"""Logging setup with basic secret redaction."""

from __future__ import annotations

import logging
from pathlib import Path


class RedactingFilter(logging.Filter):
    """Prevent accidental secret values from appearing in logs."""

    SECRET_MARKERS = (
        "GOOGLE_API_KEY",
        "OPENAI_API_KEY",
        "api_key",
        "token",
        "password",
    )

    def filter(self, record: logging.LogRecord) -> bool:
        message = str(record.getMessage())
        for marker in self.SECRET_MARKERS:
            if marker in message:
                record.msg = "[redacted log message containing secret marker]"
                record.args = ()
                break
        return True


def setup_logger(logs_dir: Path) -> logging.Logger:
    """Configure the package logger."""
    logs_dir.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("qa_multi_agent")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")

    file_handler = logging.FileHandler(logs_dir / "agent.log", encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.addFilter(RedactingFilter())
    logger.addHandler(file_handler)
    return logger
