"""Test-case utility tools."""

from __future__ import annotations

from typing import Any


def generate_test_case_id(prefix: str, index: int) -> str:
    """Generate a stable test case ID."""
    clean_prefix = prefix.upper().replace("/", "-").replace(" ", "-")
    return f"{clean_prefix}-TC-{index:03d}"


def generate_test_scenario_id(prefix: str, index: int) -> str:
    """Generate a stable scenario ID."""
    clean_prefix = prefix.upper().replace("/", "-").replace(" ", "-")
    return f"{clean_prefix}-SC-{index:03d}"


def classify_test_type(text: str) -> dict[str, Any]:
    """Classify a scenario or case based on keywords."""
    lower = text.lower()
    if any(
        term in lower for term in ["missing", "invalid", "fail", "error", "timeout"]
    ):
        test_type = "Negative"
    elif any(
        term in lower for term in ["boundary", "minimum", "maximum", "range", "limit"]
    ):
        test_type = "Boundary"
    elif any(
        term in lower for term in ["schema", "status code", "payload", "authorization"]
    ):
        test_type = "API"
    elif any(term in lower for term in ["permission", "security", "auth"]):
        test_type = "Security"
    elif any(
        term in lower for term in ["ui", "keyboard", "dialog", "snackbar", "responsive"]
    ):
        test_type = "UI"
    else:
        test_type = "Functional"
    return {"test_type": test_type, "matched_text": text}


def make_test_case(
    *,
    scenario_id: str,
    scenario_title: str,
    scenario_description: str,
    test_case_id: str,
    title: str,
    description: str,
    platform: str,
    priority: str,
    steps: list[str],
    expected_result: str,
    test_data: list[str],
    preconditions: list[str] | None = None,
    notes: str = "",
) -> dict[str, Any]:
    """Create a test case with the required report fields."""
    classified = classify_test_type(" ".join([title, description, expected_result]))
    return {
        "test_scenario_id": scenario_id,
        "scenario_title": scenario_title,
        "scenario_description": scenario_description,
        "test_case_id": test_case_id,
        "title": title,
        "description": description,
        "priority": priority,
        "test_type": classified["test_type"],
        "platform": platform,
        "preconditions": preconditions
        or [
            "The tester has opened the relevant screen or endpoint in a prepared test environment."
        ],
        "test_data": test_data,
        "steps": steps,
        "expected_result": expected_result,
        "actual_result": "",
        "status": "Not Run",
        "notes": notes,
        "automation_candidate": "",
        "automation_reason": "",
    }
