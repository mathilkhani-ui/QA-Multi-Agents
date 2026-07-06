from pathlib import Path
from shutil import rmtree
from uuid import uuid4

from qa_multi_agent.config import Settings
from qa_multi_agent.workflow.qa_workflow import QAWorkflow


def test_workflow_adapts_to_counterparty_requirement() -> None:
    base = Path.cwd() / "runs" / "test_workflow" / uuid4().hex
    try:
        settings = Settings(
            project_root=Path.cwd(),
            llm_provider="mock",
            model_name="mock-qa-agent",
            runs_dir=base / "runs",
            logs_dir=base / "logs",
            memory_path=base / "memory.json",
        )
        requirement = """
As a user, I want to enter my counterparty's information so that I can send
that counterparty's sales invoices to the Taxpayers System through the application.

Fields:
Individual
First Name*
Last Name*
Economic Code*
National ID*

Acceptance Criteria:
When the user selects Individual, Legal Entity, Partnership, or Foreign Nationals,
the related fields must change accordingly, based on the design.
Until all required fields are entered, the Submit button must remain disabled.
"""

        result = QAWorkflow(settings=settings).run(
            requirement,
            requirement_name="Counterparty Registration",
        )
        fields = result["output"]["requirement_analysis"]["extracted_fields"]
        test_scenarios = result["output"]["test_scenarios"]
        test_cases = result["output"]["test_cases"]
        executions = result["output"]["jira_xray_drafts"]["xray_test_execution_draft"][
            "draft_payload"
        ]["executions"]
        report = (Path(result["run_dir"]) / "final_report.md").read_text(
            encoding="utf-8"
        )

        assert "counterparty-registration" == Path(result["run_dir"]).name
        assert "counterparty" in report.lower()
        assert "Taxpayers System" in report
        assert "Economic Code" in fields
        assert test_scenarios
        assert test_cases
        assert test_scenarios[0]["test_cases"]
        assert (
            test_scenarios[0]["test_cases"][0]["test_scenario_id"]
            == test_scenarios[0]["test_scenario_id"]
        )
        assert "gherkin" not in test_scenarios[0]
        first_case = test_scenarios[0]["test_cases"][0]
        assert (
            first_case["gherkin"].splitlines()[0]
            == f"Feature: Counterparty - {first_case['title']}"
        )
        assert "gherkin_scenarios" not in result["output"]
        assert "## Gherkin Scenarios" not in report
        assert "android_tests" not in result["output"]
        assert "Android Test Execution" in executions
        assert executions["Android Test Execution"]["requires_human_selection"] is True
        assert not any(field.lower().startswith("when ") for field in fields)
        assert "dynamic fee calculation" not in report.lower()
        assert "card-to-card" not in report.lower()
    finally:
        rmtree(base, ignore_errors=True)


def test_workflow_reuses_named_run_directory_for_revisions() -> None:
    base = Path.cwd() / "runs" / "test_workflow" / uuid4().hex
    try:
        settings = Settings(
            project_root=Path.cwd(),
            llm_provider="mock",
            model_name="mock-qa-agent",
            runs_dir=base / "runs",
            logs_dir=base / "logs",
            memory_path=base / "memory.json",
        )
        workflow = QAWorkflow(settings=settings)
        requirement_name = "Counterparty Registration"
        first_requirement = "As a user, I want to register a counterparty."
        second_requirement = "As a user, I want to register a counterparty and validate the Economic Code."

        first_result = workflow.run(
            first_requirement,
            requirement_name=requirement_name,
        )
        second_result = workflow.run(
            second_requirement,
            requirement_name=requirement_name,
        )

        report = (Path(second_result["run_dir"]) / "final_report.md").read_text(
            encoding="utf-8"
        )

        assert first_result["run_dir"] == second_result["run_dir"]
        assert second_result["run_dir"].name == "counterparty-registration"
        assert "Economic Code" in report
    finally:
        rmtree(base, ignore_errors=True)
