"""QA Review and Evaluation Agent."""

from __future__ import annotations

from qa_multi_agent.agents.base_agent import BaseAgent
from qa_multi_agent.evaluation.evaluator import DeterministicEvaluator
from qa_multi_agent.models import AgentContext


class QAReviewEvaluationAgent(BaseAgent):
    """Review final coverage and provide deterministic scores."""

    def _run(self, context: AgentContext) -> dict:
        output = context.state.get("assembled_output", {})
        evaluation = DeterministicEvaluator().evaluate(output)
        gaps = []
        checks = evaluation["checks"]
        if not checks["has_negative_tests"]:
            gaps.append(
                "Add stronger negative tests for validation and failure behavior."
            )
        if not checks["has_boundary_tests"]:
            gaps.append("Add explicit lower/upper boundary tests.")
        if not checks["has_test_cases"]:
            gaps.append("Add requirement-level test cases.")
        if not checks["has_api_execution_draft"]:
            gaps.append("Add API Test Execution assignment draft.")
        gaps.extend(evaluation["suggestions"])
        return {
            "coverage_gaps": gaps,
            "duplicate_test_risk": (
                "Low; current cases are platform-neutral and should be assigned "
                "to Android, PWA/Web, or API execution by human review."
            ),
            "unsupported_assumptions": output.get("requirement_analysis", {}).get(
                "assumptions", []
            ),
            "scores": evaluation["scores"],
            "checks": evaluation["checks"],
            "improvement_suggestions": evaluation["suggestions"],
        }
