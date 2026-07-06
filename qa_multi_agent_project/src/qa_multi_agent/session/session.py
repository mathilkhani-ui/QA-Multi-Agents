"""Session model."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from qa_multi_agent.models import utc_now_iso


@dataclass
class Session:
    """Local session with event history and mutable state."""

    session_id: str
    user_id: str
    events: list[dict[str, Any]] = field(default_factory=list)
    state: dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
