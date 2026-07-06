"""Single Test Agent."""

from __future__ import annotations

from qa_multi_agent.agents.base_agent import BaseAgent
from qa_multi_agent.models import AgentContext
from qa_multi_agent.tools.test_case_tools import (
    generate_test_case_id,
    generate_test_scenario_id,
    make_test_case,
)


class TestAgent(BaseAgent):
    """Generate platform-neutral test scenarios and test cases."""

    def _run(self, context: AgentContext) -> dict:
        analysis = context.state.get("requirement_analysis", {})
        primary_object = analysis.get("primary_object", "feature")
        fields = analysis.get("extracted_fields", [])
        entity_types = analysis.get("entity_types", ["available type"])
        external_systems = analysis.get("external_systems", ["external system"])
        field_text = ", ".join(fields[:8]) if fields else "required fields"
        entity_text = ", ".join(entity_types)
        system_text = ", ".join(external_systems)

        scenarios = [
            self._scenario(
                scenario_id=generate_test_scenario_id("QA", 1),
                title=f"{primary_object.title()} dynamic field behavior",
                description="Validate field visibility and value handling when the selected type changes.",
                feature_summary=analysis.get("feature_summary", primary_object),
                primary_object=primary_object,
                test_cases=[
                    make_test_case(
                        scenario_id=generate_test_scenario_id("QA", 1),
                        scenario_title=f"{primary_object.title()} dynamic field behavior",
                        scenario_description="Validate field visibility and value handling when the selected type changes.",
                        test_case_id=generate_test_case_id("QA", 1),
                        title=f"Display correct fields for each {primary_object} type",
                        description=f"Verify the correct fields are shown for {entity_text}.",
                        platform="Execution Assignment Pending",
                        priority="High",
                        test_data=[f"Types: {entity_text}", f"Fields: {field_text}"],
                        steps=[
                            f"Open the {primary_object} flow",
                            "Select each available type one by one",
                            "Observe displayed fields and required markers",
                        ],
                        expected_result="Only the fields that belong to the selected type are visible, and the layout matches the design.",
                        notes="Human review decides Android, PWA/Web, API, or combined execution.",
                    ),
                    make_test_case(
                        scenario_id=generate_test_scenario_id("QA", 1),
                        scenario_title=f"{primary_object.title()} dynamic field behavior",
                        scenario_description="Validate field visibility and value handling when the selected type changes.",
                        test_case_id=generate_test_case_id("QA", 2),
                        title="Clear or validate stale values when type changes",
                        description="Verify switching type does not preserve invalid stale data silently.",
                        platform="Execution Assignment Pending",
                        priority="Medium",
                        test_data=[
                            f"Types: {entity_text}",
                            "Partially completed form",
                        ],
                        steps=[
                            "Select one type and enter valid values",
                            "Switch to a different type",
                            "Observe visible fields, hidden fields, and Submit state",
                        ],
                        expected_result="Values that no longer belong to the chosen type are cleared, revalidated, or ignored exactly as the design expects.",
                        notes="Expected preservation rules should be confirmed with product/design.",
                    ),
                ],
            ),
            self._scenario(
                scenario_id=generate_test_scenario_id("QA", 2),
                title=f"{primary_object.title()} validation rules",
                description="Validate required-field, format, and boundary behavior before submission.",
                feature_summary=analysis.get("feature_summary", primary_object),
                primary_object=primary_object,
                test_cases=[
                    make_test_case(
                        scenario_id=generate_test_scenario_id("QA", 2),
                        scenario_title=f"{primary_object.title()} validation rules",
                        scenario_description="Validate required-field, format, and boundary behavior before submission.",
                        test_case_id=generate_test_case_id("QA", 3),
                        title="Keep Submit disabled until all required fields are entered",
                        description="Verify missing required fields prevent submission.",
                        platform="Execution Assignment Pending",
                        priority="High",
                        test_data=[
                            "Empty required fields",
                            f"Required fields: {field_text}",
                        ],
                        steps=[
                            f"Open the {primary_object} flow",
                            "Select a type with required fields",
                            "Leave one required field empty",
                            "Observe the Submit button",
                        ],
                        expected_result="Submit stays disabled until every required field for the selected type has been completed.",
                        notes="Strong candidate for Android/PWA UI execution after human assignment.",
                    ),
                    make_test_case(
                        scenario_id=generate_test_scenario_id("QA", 2),
                        scenario_title=f"{primary_object.title()} validation rules",
                        scenario_description="Validate required-field, format, and boundary behavior before submission.",
                        test_case_id=generate_test_case_id("QA", 4),
                        title="Validate identifier and text field boundaries",
                        description="Check minimum, maximum, malformed, and invalid-character field values.",
                        platform="Execution Assignment Pending",
                        priority="High",
                        test_data=[
                            "Minimum valid length",
                            "Maximum valid length",
                            "Too-short value",
                            "Too-long value",
                            "Malformed identifier",
                        ],
                        steps=[
                            f"Open the {primary_object} flow or API endpoint",
                            "Enter or send each boundary value",
                            "Observe validation result and Submit/API response",
                        ],
                        expected_result="Valid boundary values are accepted, and invalid ones are rejected with a clear, specific message.",
                        notes="Can be split into Android, PWA/Web, and API execution after review.",
                    ),
                ],
            ),
            self._scenario(
                scenario_id=generate_test_scenario_id("QA", 3),
                title=f"{primary_object.title()} submission and external validation",
                description="Validate success and failure paths around submission and external validation.",
                feature_summary=analysis.get("feature_summary", primary_object),
                primary_object=primary_object,
                test_cases=[
                    make_test_case(
                        scenario_id=generate_test_scenario_id("QA", 3),
                        scenario_title=f"{primary_object.title()} submission and external validation",
                        scenario_description="Validate success and failure paths around submission and external validation.",
                        test_case_id=generate_test_case_id("QA", 5),
                        title=f"Submit valid {primary_object} data successfully",
                        description=f"Verify successful {primary_object} registration with valid data.",
                        platform="Execution Assignment Pending",
                        priority="High",
                        test_data=[
                            f"Valid {primary_object} payload",
                            f"External system: {system_text}",
                        ],
                        steps=[
                            f"Enter valid {primary_object} data",
                            f"Ensure {system_text} validation succeeds",
                            "Submit the form or API request",
                        ],
                        expected_result=f"The {primary_object} is accepted once, the user sees a success confirmation, and the record is created.",
                        notes="Human review decides whether this belongs in UI, API, or end-to-end execution.",
                    ),
                    make_test_case(
                        scenario_id=generate_test_scenario_id("QA", 3),
                        scenario_title=f"{primary_object.title()} submission and external validation",
                        scenario_description="Validate success and failure paths around submission and external validation.",
                        test_case_id=generate_test_case_id("QA", 6),
                        title="Do not register when external validation fails",
                        description=f"Simulate failed {system_text} connection or invalid validation response.",
                        platform="Execution Assignment Pending",
                        priority="High",
                        test_data=[
                            f"{system_text} unavailable",
                            "Invalid identifier/code",
                        ],
                        steps=[
                            f"Enter otherwise valid {primary_object} data",
                            "Simulate external validation failure",
                            "Submit the form or API request",
                        ],
                        expected_result=f"The user sees a clear failure message, and the {primary_object} is not registered.",
                        notes="Needs Mock/Stub for external-system failure.",
                    ),
                ],
            ),
            self._scenario(
                scenario_id=generate_test_scenario_id("QA", 4),
                title=f"{primary_object.title()} access and duplicate control",
                description="Validate authorization, session, and duplicate behavior.",
                feature_summary=analysis.get("feature_summary", primary_object),
                primary_object=primary_object,
                test_cases=[
                    make_test_case(
                        scenario_id=generate_test_scenario_id("QA", 4),
                        scenario_title=f"{primary_object.title()} access and duplicate control",
                        scenario_description="Validate authorization, session, and duplicate behavior.",
                        test_case_id=generate_test_case_id("QA", 7),
                        title="Reject unauthorized or expired-session submission",
                        description="Verify unauthorized users and expired sessions cannot submit data.",
                        platform="Execution Assignment Pending",
                        priority="Medium",
                        test_data=[
                            "Expired session",
                            "Missing token",
                            "User without permission",
                        ],
                        steps=[
                            "Prepare unauthorized or expired-session state",
                            f"Attempt to submit valid {primary_object} data",
                            "Observe UI message or API response",
                        ],
                        expected_result="The action is blocked with a clear authorization or session message, and no data is created.",
                        notes="API execution is likely; UI execution may also be needed.",
                    ),
                    make_test_case(
                        scenario_id=generate_test_scenario_id("QA", 4),
                        scenario_title=f"{primary_object.title()} access and duplicate control",
                        scenario_description="Validate authorization, session, and duplicate behavior.",
                        test_case_id=generate_test_case_id("QA", 8),
                        title=f"Prevent duplicate {primary_object} registration",
                        description="Verify duplicate identifier/code or identical payload handling.",
                        platform="Execution Assignment Pending",
                        priority="Medium",
                        test_data=[
                            "Existing identifier/code",
                            "Repeated valid payload",
                        ],
                        steps=[
                            f"Register or prepare an existing {primary_object}",
                            "Submit the same identifier/code or payload again",
                            "Observe validation result",
                        ],
                        expected_result="The duplicate submission is rejected or handled idempotently, so only one record exists.",
                        notes="Needs Stable Test Data.",
                    ),
                ],
            ),
        ]

        cases = []
        for scenario in scenarios:
            cases.extend(scenario["test_cases"])
        for scenario in scenarios:
            for case in scenario["test_cases"]:
                case["gherkin"] = self._case_gherkin(
                    primary_object=primary_object,
                    case=case,
                )
        return {"test_scenarios": scenarios, "test_cases": cases}

    def _scenario(
        self,
        *,
        scenario_id: str,
        title: str,
        description: str,
        feature_summary: str,
        primary_object: str,
        test_cases: list[dict],
    ) -> dict:
        return {
            "test_scenario_id": scenario_id,
            "scenario_title": title,
            "scenario_description": description,
            "feature": feature_summary,
            "primary_object": primary_object,
            "test_cases": test_cases,
        }

    def _case_gherkin(self, *, primary_object: str, case: dict) -> str:
        steps = case.get("steps", [])
        when_step = steps[0] if steps else f"the tester executes {case['test_case_id']}"
        and_steps = steps[1:]
        feature_title = f"{primary_object.title()} - {case['title']}"
        lines = [
            f"Feature: {feature_title}",
            f"  Scenario: {case['test_case_id']} - {case['title']}",
            "    Given the tester is working in a prepared environment",
            f"    And {case['preconditions'][0]}",
            f"    When {when_step}",
        ]
        lines.extend(f"    And {step}" for step in and_steps)
        lines.append(f"    Then {case['expected_result']}")
        return "\n".join(lines)
