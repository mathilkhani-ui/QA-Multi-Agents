from qa_multi_agent.tools.rendering_tools import render_markdown_report


def test_render_markdown_report_contains_required_sections() -> None:
    output = {
        "requirement_analysis": {
            "feature_summary": "Feature summary.",
            "assumptions": ["Assumption"],
            "open_questions": ["Question"],
            "risks": ["Risk"],
        },
        "test_plan": {"scope": ["Scope"]},
        "test_scenarios": [
            {
                "test_scenario_id": "QA-SC-001",
                "scenario_title": "Scenario parent",
                "scenario_description": "Scenario grouping description.",
                "test_cases": [
                    {
                        "test_case_id": "QA-TC-001",
                        "title": "Child test case",
                        "gherkin": "Feature: Example\n  Scenario: Child test case\n    Given x\n    When y\n    Then z",
                    }
                ],
            }
        ],
        "test_cases": [{"test_case_id": "QA-TC-001"}],
        "test_data": {"valid": ["Valid data"]},
        "automation_matrix": [],
        "jira_xray_drafts": {"jira_task_titles": ["Task"]},
        "qa_review": {"scores": {"clarity": 5}},
        "metrics_summary": {"number_of_generated_test_cases": 0},
    }

    markdown = render_markdown_report(output)

    assert "## Feature Summary" in markdown
    assert "## Test Scenarios and Test Cases" in markdown
    assert "## Gherkin Scenarios" not in markdown
    assert "### QA-SC-001 - Scenario parent" in markdown
    assert "Scenario grouping description." in markdown
    assert "#### QA-TC-001 - Child test case" in markdown
    assert "## Automation Candidate Matrix" in markdown
    assert "## QA Review and Evaluation" in markdown
    assert "```gherkin" in markdown
    scenario_section = markdown.split("#### QA-TC-001", maxsplit=1)[0]
    assert "```gherkin" not in scenario_section
    requirement_analysis = markdown.split("## Assumptions", maxsplit=1)[0]
    assert "**Assumptions:**" not in requirement_analysis
    assert "**Open Questions:**" not in requirement_analysis
    assert "**Risks:**" not in requirement_analysis
