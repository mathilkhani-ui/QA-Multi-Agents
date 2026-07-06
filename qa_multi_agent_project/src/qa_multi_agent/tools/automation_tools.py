"""Automation classification tools."""

from __future__ import annotations

from typing import Any


def classify_automation_candidate(test_case: dict[str, Any]) -> dict[str, str]:
    """Classify automation suitability for a single test case."""
    platform = test_case.get("platform", "")
    text = " ".join(
        str(test_case.get(key, ""))
        for key in ["title", "description", "expected_result", "notes", "test_type"]
    ).lower()

    if "unstable" in text or "visual polish" in text:
        return {
            "classification": "Manual Only",
            "reason": "Requires subjective judgement or unstable behavior.",
        }
    if "backend-configured" in text or "range" in text or "fee" in text:
        data_note = "Needs Stable Test Data"
    elif "mock" in text or "timeout" in text or "failure" in text:
        data_note = "Needs Mock/Stub"
    else:
        data_note = ""

    if platform == "Android":
        classification = "Android Automation Candidate"
        reason = "Good fit for Appium/Python once selectors and test data are stable."
    elif platform == "PWA-Web":
        classification = "PWA/Web Automation Candidate"
        reason = "Good fit for Selenium or Vibium/Python browser automation."
    elif platform == "Backend-API":
        classification = "API Automation Candidate"
        reason = "Good fit for Robot Framework API checks with controlled payloads."
    elif platform == "Execution Assignment Pending":
        classification = "Not Automatable Now"
        reason = (
            "Requires human assignment to Android Test Execution, "
            "PWA Test Execution, API Test Execution, or a combined flow first."
        )
    else:
        classification = "Not Automatable Now"
        reason = "Platform or execution path is not defined."

    if data_note:
        reason = f"{reason} {data_note}."
    return {"classification": classification, "reason": reason}
