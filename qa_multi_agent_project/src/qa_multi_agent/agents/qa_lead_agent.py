"""QA Lead Agent coordinator."""

from __future__ import annotations

import logging

from qa_multi_agent.adk_compat import Agent, Tool
from qa_multi_agent.agents.automation_strategy_agent import AutomationStrategyAgent
from qa_multi_agent.agents.jira_xray_draft_agent import JiraXrayDraftAgent
from qa_multi_agent.agents.qa_review_agent import QAReviewEvaluationAgent
from qa_multi_agent.agents.requirement_analysis_agent import RequirementAnalysisAgent
from qa_multi_agent.agents.test_agent import TestAgent
from qa_multi_agent.agents.test_data_agent import TestDataAgent
from qa_multi_agent.agents.test_plan_agent import TestPlanAgent
from qa_multi_agent.llm.base import BaseLLMClient
from qa_multi_agent.models import AgentContext, AgentResult
from qa_multi_agent.tools.approval_tools import request_human_approval
from qa_multi_agent.tools.automation_tools import classify_automation_candidate
from qa_multi_agent.tools.draft_tools import (
    create_jira_issue_draft,
    create_xray_test_execution_draft,
    create_xray_test_plan_draft,
    trigger_gitlab_pipeline_draft,
)
from qa_multi_agent.tools.rendering_tools import (
    render_json_output,
    render_markdown_report,
)
from qa_multi_agent.tools.requirement_tools import (
    detect_platforms,
    parse_requirement_text,
)
from qa_multi_agent.tools.test_case_tools import (
    classify_test_type,
    generate_test_case_id,
)
from qa_multi_agent.tools.validation_tools import validate_qa_output

ROOT_AGENT_INSTRUCTION = """
You are the QA Lead Agent for a local QA multi-agent system.

Analyze the user's requirement, coordinate specialist QA capabilities, and
produce a safe local QA package containing requirement analysis, a test plan,
Gherkin test scenarios with child test cases, test data, automation readiness,
Jira/Xray drafts, and QA evaluation.

Use one generic Test Agent for test scenario and test case generation. Do not
create separate Android, PWA/Web, or API test-generation agents. The execution
buckets are Android Test Execution, PWA Test Execution, and API Test Execution;
they are draft execution buckets that require human assignment.

Never call real Jira, Xray, GitLab, database, or external write APIs in the MVP.
Use local draft tools and require human approval before any future write action.
Never print, log, or store API keys or secrets.
""".strip()


root_agent = Agent(
    model="gemini-2.5-flash",
    name="qa_lead_agent",
    description=(
        "Root QA Lead Agent that coordinates requirement analysis, test planning, "
        "Gherkin test generation, draft Jira/Xray output, and deterministic QA review."
    ),
    instruction=ROOT_AGENT_INSTRUCTION,
    tools=[
        Tool(
            name="parse_requirement_text",
            description="Extract feature summary, fields, business rules, risks, assumptions, and questions.",
            function=parse_requirement_text,
        ),
        Tool(
            name="detect_platforms",
            description="Detect target platforms while excluding iOS by project preference.",
            function=detect_platforms,
        ),
        Tool(
            name="generate_test_case_id",
            description="Generate stable QA test case IDs.",
            function=generate_test_case_id,
        ),
        Tool(
            name="classify_test_type",
            description="Classify a test case as functional, negative, boundary, UI, API, security, integration, or regression.",
            function=classify_test_type,
        ),
        Tool(
            name="classify_automation_candidate",
            description="Classify automation readiness after human execution assignment.",
            function=classify_automation_candidate,
        ),
        Tool(
            name="validate_qa_output",
            description="Validate the final QA output structure.",
            function=validate_qa_output,
        ),
        Tool(
            name="render_markdown_report",
            description="Render final QA output as Markdown.",
            function=render_markdown_report,
        ),
        Tool(
            name="render_json_output",
            description="Render final QA output as JSON-compatible data.",
            function=render_json_output,
        ),
        Tool(
            name="request_human_approval",
            description="Create a human approval request before any future write action.",
            function=request_human_approval,
        ),
        Tool(
            name="create_jira_issue_draft",
            description="Create a local-only Jira issue draft without calling Jira APIs.",
            function=create_jira_issue_draft,
        ),
        Tool(
            name="create_xray_test_plan_draft",
            description="Create a local-only Xray Test Plan draft.",
            function=create_xray_test_plan_draft,
        ),
        Tool(
            name="create_xray_test_execution_draft",
            description="Create local-only Android, PWA, and API Test Execution draft buckets.",
            function=create_xray_test_execution_draft,
        ),
        Tool(
            name="trigger_gitlab_pipeline_draft",
            description="Create a local-only GitLab pipeline trigger draft without calling GitLab.",
            function=trigger_gitlab_pipeline_draft,
        ),
    ],
)


class QALeadAgent:
    """Root coordinator that runs specialist agents in a deterministic sequence."""

    name = "QA Lead Agent"

    def __init__(self, llm_client: BaseLLMClient, logger: logging.Logger) -> None:
        self.logger = logger
        self.specialists = [
            RequirementAnalysisAgent("Requirement Analysis Agent", llm_client, logger),
            TestPlanAgent("Test Plan Agent", llm_client, logger),
            TestAgent("Test Agent", llm_client, logger),
            TestDataAgent("Test Data Agent", llm_client, logger),
            AutomationStrategyAgent("Automation Strategy Agent", llm_client, logger),
            JiraXrayDraftAgent("Jira/Xray Draft Agent", llm_client, logger),
            QAReviewEvaluationAgent("QA Review & Evaluation Agent", llm_client, logger),
        ]

    def coordinate(self, context: AgentContext) -> tuple[dict, list[AgentResult]]:
        """Run every specialist and assemble final output."""
        self.logger.info("Agent start: %s", self.name)
        results: list[AgentResult] = []
        output: dict = {}

        for agent in self.specialists:
            if agent.name == "Automation Strategy Agent":
                context.state["all_test_cases"] = output.get("test_cases", [])
            if agent.name == "Jira/Xray Draft Agent":
                context.state["all_test_cases"] = output.get("test_cases", [])
                context.state["test_scenarios"] = output.get("test_scenarios", [])
            if agent.name == "QA Review & Evaluation Agent":
                context.state["assembled_output"] = output

            result = agent.run(context)
            results.append(result)
            self._merge_output(agent.name, result.output, output, context)

        self.logger.info("Agent end: %s", self.name)
        return output, results

    @staticmethod
    def _merge_output(
        agent_name: str, agent_output: dict, output: dict, context: AgentContext
    ) -> None:
        if agent_name == "Requirement Analysis Agent":
            output["requirement_analysis"] = agent_output
            context.state["requirement_analysis"] = agent_output
        elif agent_name == "Test Plan Agent":
            output["test_plan"] = agent_output
        elif agent_name == "Test Agent":
            output["test_scenarios"] = agent_output.get("test_scenarios", [])
            output["test_cases"] = agent_output.get("test_cases", [])
            context.state["test_scenarios"] = output["test_scenarios"]
        elif agent_name == "Test Data Agent":
            output["test_data"] = agent_output
        elif agent_name == "Automation Strategy Agent":
            output["automation_matrix"] = agent_output.get("automation_matrix", [])
            output["test_cases"] = agent_output.get("updated_test_cases", [])
            QALeadAgent._sync_scenario_cases(output)
        elif agent_name == "Jira/Xray Draft Agent":
            output["jira_xray_drafts"] = agent_output.get("drafts", {})
        elif agent_name == "QA Review & Evaluation Agent":
            output["qa_review"] = agent_output

    @staticmethod
    def _sync_scenario_cases(output: dict) -> None:
        updated_by_id = {
            case["test_case_id"]: case for case in output.get("test_cases", [])
        }
        for scenario in output.get("test_scenarios", []):
            scenario["test_cases"] = [
                updated_by_id.get(case["test_case_id"], case)
                for case in scenario.get("test_cases", [])
            ]
