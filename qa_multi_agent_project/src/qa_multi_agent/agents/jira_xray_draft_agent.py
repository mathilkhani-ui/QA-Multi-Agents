"""Jira/Xray Draft Agent."""

from __future__ import annotations

from qa_multi_agent.agents.base_agent import BaseAgent
from qa_multi_agent.models import AgentContext
from qa_multi_agent.tools.draft_tools import (
    create_jira_issue_draft,
    create_xray_test_execution_draft,
    create_xray_test_plan_draft,
    trigger_gitlab_pipeline_draft,
)


class JiraXrayDraftAgent(BaseAgent):
    """Generate local-only Jira/Xray/GitLab drafts."""

    def _run(self, context: AgentContext) -> dict:
        analysis = context.state.get("requirement_analysis", {})
        all_cases = context.state.get("all_test_cases", [])
        feature_summary = analysis.get("feature_summary", "Requirement coverage")
        primary_object = analysis.get("primary_object", "feature")
        jira_titles = [
            f"QA: Validate {primary_object} - {case['title']}" for case in all_cases
        ]
        test_plan_payload = {
            "title": f"Xray Test Plan - {feature_summary}",
            "platforms": ["Android", "PWA/Web", "Backend/API"],
            "scope": feature_summary,
            "test_case_ids": [case["test_case_id"] for case in all_cases],
        }
        candidate_ids = [case["test_case_id"] for case in all_cases]
        executions = {
            "Android Test Execution": {
                "assigned_test_case_ids": [],
                "candidate_test_case_ids": candidate_ids,
                "requires_human_selection": True,
                "message": "A human reviewer should decide which candidate cases fit Android execution best.",
            },
            "PWA Test Execution": {
                "assigned_test_case_ids": [],
                "candidate_test_case_ids": candidate_ids,
                "requires_human_selection": True,
                "message": "A human reviewer should decide which candidate cases fit PWA/Web execution best.",
            },
            "API Test Execution": {
                "assigned_test_case_ids": [],
                "candidate_test_case_ids": candidate_ids,
                "requires_human_selection": True,
                "message": "A human reviewer should decide which candidate cases fit API execution best.",
            },
        }
        drafts = {
            "jira_task_titles": jira_titles,
            "jira_issue_draft": create_jira_issue_draft(
                {
                    "summary": f"QA coverage for {primary_object}",
                    "description": feature_summary,
                    "labels": ["qa", "draft", "multi-agent"],
                }
            ),
            "xray_test_plan_draft": create_xray_test_plan_draft(test_plan_payload),
            "xray_test_execution_draft": create_xray_test_execution_draft(
                {
                    "title": f"Xray Test Execution - {primary_object.title()} MVP",
                    "executions": executions,
                }
            ),
            "gitlab_pipeline_draft": trigger_gitlab_pipeline_draft(
                {
                    "branch": "main",
                    "variables": {"LLM_PROVIDER": "mock"},
                    "message": "Draft only. No GitLab API call was made.",
                }
            ),
        }
        return {"drafts": drafts}
