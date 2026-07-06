"""Automation Strategy Agent."""

from __future__ import annotations

from qa_multi_agent.agents.base_agent import BaseAgent
from qa_multi_agent.models import AgentContext
from qa_multi_agent.tools.automation_tools import classify_automation_candidate


class AutomationStrategyAgent(BaseAgent):
    """Classify scenarios/test cases for automation suitability."""

    def _run(self, context: AgentContext) -> dict:
        all_cases = context.state.get("all_test_cases", [])
        matrix = []
        for case in all_cases:
            result = classify_automation_candidate(case)
            case["automation_candidate"] = result["classification"]
            case["automation_reason"] = result["reason"]
            matrix.append(
                {
                    "test_case_id": case["test_case_id"],
                    "platform": case["platform"],
                    "classification": result["classification"],
                    "reason": result["reason"],
                }
            )
        return {"automation_matrix": matrix, "updated_test_cases": all_cases}
