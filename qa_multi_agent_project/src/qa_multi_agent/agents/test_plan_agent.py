"""Test Plan Agent."""

from __future__ import annotations

from qa_multi_agent.agents.base_agent import BaseAgent
from qa_multi_agent.models import AgentContext


class TestPlanAgent(BaseAgent):
    """Create a shared Android, PWA/Web, and Backend/API test plan."""

    def _run(self, context: AgentContext) -> dict:
        analysis = context.state.get("requirement_analysis", {})
        primary_object = analysis.get("primary_object", "feature")
        fields = analysis.get("extracted_fields", [])
        external_systems = analysis.get("external_systems", [])
        return {
            "scope": [
                f"Validate the {primary_object} workflow described in the requirement.",
                "Validate dynamic UI behavior, required fields, submit behavior, and messages.",
                "Android native UI, PWA/Web UI, and Backend/API behavior.",
                "Positive, negative, boundary, regression, and integration coverage.",
            ],
            "out_of_scope": [
                "iOS testing.",
                "Real Jira/Xray/GitLab writes in MVP.",
                "Production data writes or external-system changes.",
            ],
            "test_types": [
                "Functional",
                "Negative",
                "Boundary",
                "UI",
                "API",
                "Security",
                "Integration",
                "Regression",
            ],
            "entry_criteria": [
                "Requirement and acceptance criteria are available.",
                "Design specification and field rules are available.",
                "Test environment can simulate success, validation failure, timeout, and boundary data.",
            ],
            "exit_criteria": [
                "High-priority test cases pass or have accepted defects.",
                "No critical field visibility, validation, submission, or integration regressions remain.",
                "Automation candidates are classified with prerequisites.",
            ],
            "environment": [
                "Local QA workflow with mock LLM provider.",
                "Android test device/emulator when automation is added.",
                "Supported browsers for PWA/Web when automation is added.",
                "Backend/API test environment with safe non-production data.",
            ],
            "test_data": [
                "Valid values for each required field.",
                "Invalid, empty, duplicate, expired, and role-based data.",
                f"Fields in scope: {', '.join(fields) if fields else 'to be confirmed'}.",
            ],
            "risks": [
                "Dynamic field switching may show incorrect fields or preserve stale values.",
                "Unclear validation rules may lead to inconsistent expected results.",
                "External-system checks may fail, timeout, or return ambiguous validation responses.",
            ],
            "regression_scope": [
                f"{primary_object.title()} creation or submission flow.",
                "Field visibility and required-field validation.",
                "Success and failure message handling.",
                "API validation and authorization behavior.",
                f"External systems: {', '.join(external_systems) if external_systems else 'none identified'}.",
            ],
            "reporting": [
                "Final Markdown report.",
                "Structured JSON output.",
                "Trace and metrics per run.",
                "Local Jira/Xray draft only.",
            ],
        }
