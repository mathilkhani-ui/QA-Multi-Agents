from qa_multi_agent.evaluation.evaluator import DeterministicEvaluator


def test_evaluator_scores_complete_output() -> None:
    output = {
        "requirement_analysis": {
            "open_questions": ["What are boundaries?"],
            "assumptions": ["Backend ranges are configured."],
        },
        "test_cases": [
            {
                "title": "negative boundary required field",
                "gherkin": "Feature: Case-specific feature",
            }
        ],
        "test_data": {"boundary": ["minimum"]},
        "automation_matrix": [{"test_case_id": "API-TC-001"}],
        "jira_xray_drafts": {
            "xray_test_plan_draft": {},
            "xray_test_execution_draft": {
                "draft_payload": {
                    "executions": {
                        "Android Test Execution": {},
                        "PWA Test Execution": {},
                        "API Test Execution": {},
                    }
                }
            },
        },
    }

    result = DeterministicEvaluator().evaluate(output)

    assert result["checks"]["has_test_cases"] is True
    assert result["scores"]["platform_coverage"] == 5
    assert result["scores"]["xray_gherkin_readiness"] == 5
