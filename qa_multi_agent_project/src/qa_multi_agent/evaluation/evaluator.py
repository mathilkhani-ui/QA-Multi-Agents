"""Deterministic evaluator for MVP output quality."""

from __future__ import annotations

from typing import Any


class DeterministicEvaluator:
    """Score output without LLM-as-judge."""

    def evaluate(self, output: dict[str, Any]) -> dict[str, Any]:
        all_cases = output.get("test_cases", [])
        case_text = " ".join(str(case).lower() for case in all_cases)
        executions = (
            output.get("jira_xray_drafts", {})
            .get("xray_test_execution_draft", {})
            .get("draft_payload", {})
            .get("executions", {})
        )
        checks = {
            "has_test_cases": bool(all_cases),
            "has_android_execution_draft": "Android Test Execution" in executions,
            "has_pwa_web_execution_draft": "PWA Test Execution" in executions,
            "has_api_execution_draft": "API Test Execution" in executions,
            "has_negative_tests": "negative" in case_text or "fail" in case_text,
            "has_boundary_tests": "boundary" in case_text or "range" in case_text,
            "has_test_data": bool(output.get("test_data")),
            "has_automation_classification": bool(output.get("automation_matrix")),
            "has_gherkin": self._has_case_gherkin(output),
            "has_open_questions": bool(
                output.get("requirement_analysis", {}).get("open_questions")
            ),
            "avoids_unsupported_assumptions": bool(
                output.get("requirement_analysis", {}).get("assumptions")
            ),
        }

        scores = {
            "requirement_coverage": self._score(
                checks["has_open_questions"]
                and checks["avoids_unsupported_assumptions"]
            ),
            "platform_coverage": self._score(
                checks["has_android_execution_draft"]
                and checks["has_pwa_web_execution_draft"]
                and checks["has_api_execution_draft"]
            ),
            "negative_coverage": self._score(checks["has_negative_tests"]),
            "boundary_coverage": self._score(checks["has_boundary_tests"]),
            "api_coverage": self._score(checks["has_api_execution_draft"]),
            "clarity": 4 if all_cases else 2,
            "automation_readiness": self._score(
                checks["has_automation_classification"]
            ),
            "xray_gherkin_readiness": self._score(
                bool(output.get("jira_xray_drafts")) and checks["has_gherkin"]
            ),
        }
        suggestions = [
            "Confirm exact boundary values and field validation rules with product/backend owners.",
            "Add concrete API contract details when backend schemas are available.",
            "Add stable selectors for Android and PWA/Web automation.",
        ]
        return {"checks": checks, "scores": scores, "suggestions": suggestions}

    @staticmethod
    def _score(condition: bool) -> int:
        return 5 if condition else 2

    @staticmethod
    def _has_case_gherkin(output: dict[str, Any]) -> bool:
        return any(bool(case.get("gherkin")) for case in output.get("test_cases", []))
