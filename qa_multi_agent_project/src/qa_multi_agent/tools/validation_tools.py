"""Validation tools for QA output."""

from __future__ import annotations

from typing import Any


def validate_qa_output(output: dict[str, Any]) -> dict[str, Any]:
    """Perform deterministic structural validation of the final output."""
    required_keys = [
        "requirement_analysis",
        "test_plan",
        "test_scenarios",
        "test_cases",
        "test_data",
        "automation_matrix",
        "jira_xray_drafts",
        "qa_review",
    ]
    missing = [key for key in required_keys if key not in output]
    return {
        "valid": not missing,
        "missing_keys": missing,
        "message": (
            "Output is structurally valid."
            if not missing
            else "Output is missing required sections."
        ),
    }
