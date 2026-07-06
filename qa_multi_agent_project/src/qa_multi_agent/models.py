"""Shared structured models for the QA workflow."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now_iso() -> str:
    """Return an ISO UTC timestamp."""
    return datetime.now(timezone.utc).isoformat()


@dataclass
class AgentContext:
    """Context passed to every agent run."""

    run_id: str
    session_id: str
    requirement_text: str
    state: dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentResult:
    """Structured result returned by an agent."""

    agent_name: str
    output: dict[str, Any]
    started_at: str
    ended_at: str
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ToolResult:
    """Structured local tool result."""

    name: str
    output: dict[str, Any]
    timestamp: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
