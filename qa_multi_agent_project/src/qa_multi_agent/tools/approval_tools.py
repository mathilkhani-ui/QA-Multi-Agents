"""Human approval safety tools."""

from __future__ import annotations

from typing import Any


def request_human_approval(action_name: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Return an approval request object without executing external actions."""
    return {
        "action_name": action_name,
        "payload": payload,
        "approved": False,
        "requires_approval": True,
        "message": "Approval required before any real external write action.",
    }
