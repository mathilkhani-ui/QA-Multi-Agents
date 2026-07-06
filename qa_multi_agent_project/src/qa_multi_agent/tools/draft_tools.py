"""Mock draft tools for Jira, Xray, and GitLab."""

from __future__ import annotations

from typing import Any


def _draft_response(name: str, payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "status": "draft_created",
        "draft_payload": payload,
        "requires_approval": True,
        "message": f"{name} draft created locally only. No external API was called.",
    }


def create_jira_issue_draft(payload: dict[str, Any]) -> dict[str, Any]:
    """Create a local-only Jira issue draft."""
    return _draft_response("Jira issue", payload)


def create_xray_test_plan_draft(payload: dict[str, Any]) -> dict[str, Any]:
    """Create a local-only Xray Test Plan draft."""
    return _draft_response("Xray Test Plan", payload)


def create_xray_test_execution_draft(payload: dict[str, Any]) -> dict[str, Any]:
    """Create a local-only Xray Test Execution draft."""
    return _draft_response("Xray Test Execution", payload)


def trigger_gitlab_pipeline_draft(payload: dict[str, Any]) -> dict[str, Any]:
    """Create a local-only GitLab pipeline trigger draft."""
    return _draft_response("GitLab pipeline trigger", payload)
