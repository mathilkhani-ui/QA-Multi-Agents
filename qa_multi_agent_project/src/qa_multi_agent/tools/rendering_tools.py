"""Render workflow output as Markdown or JSON-compatible data."""

from __future__ import annotations

import json
from typing import Any


def render_json_output(output: dict[str, Any]) -> dict[str, Any]:
    """Return a JSON-compatible representation."""
    json.dumps(output, ensure_ascii=True)
    return output


def render_markdown_report(output: dict[str, Any]) -> str:
    """Render the final QA report in the requested section order."""
    lines: list[str] = ["# QA Multi-Agent Report", ""]
    metrics = output.get("metrics_summary", {})
    analysis = output.get("requirement_analysis", {})
    analysis_summary = _without_keys(
        analysis,
        {
            "assumptions",
            "open_questions",
            "risks",
            "raw_text",
        },
    )

    _section(lines, "Feature Summary", [analysis.get("feature_summary", "")])
    _section(lines, "Requirement Analysis", _dict_lines(analysis_summary))
    _section(lines, "Assumptions", analysis.get("assumptions", []))
    _section(lines, "Open Questions", analysis.get("open_questions", []))
    _section(lines, "Risks", analysis.get("risks", []))
    _section(lines, "Test Plan", _dict_lines(output.get("test_plan", {})))
    _test_scenario_section(
        lines, "Test Scenarios and Test Cases", output.get("test_scenarios", [])
    )
    _section(lines, "Test Data", _dict_lines(output.get("test_data", {})))
    _automation_section(lines, output.get("automation_matrix", []))
    _section(lines, "Jira/Xray Drafts", _dict_lines(output.get("jira_xray_drafts", {})))
    _section(
        lines, "QA Review and Evaluation", _dict_lines(output.get("qa_review", {}))
    )
    _section(lines, "Metrics Summary", _dict_lines(metrics))
    return "\n".join(lines).strip() + "\n"


def _section(lines: list[str], title: str, content: Any, fenced: bool = False) -> None:
    lines.extend([f"## {title}", ""])
    if fenced and isinstance(content, list):
        for item in content:
            lines.extend(["```gherkin", str(item), "```", ""])
        return
    if isinstance(content, list):
        for item in content:
            if item:
                lines.append(f"- {item}")
    elif content:
        lines.append(str(content))
    lines.append("")


def _without_keys(data: dict[str, Any], excluded_keys: set[str]) -> dict[str, Any]:
    return {key: value for key, value in data.items() if key not in excluded_keys}


def _dict_lines(data: dict[str, Any]) -> list[str]:
    rendered = []
    for key, value in data.items():
        label = key.replace("_", " ").title()
        if isinstance(value, list):
            rendered.append(f"**{label}:**")
            rendered.extend(f"  - {item}" for item in value)
        elif isinstance(value, dict):
            rendered.append(
                f"**{label}:** {json.dumps(value, indent=2, ensure_ascii=True)}"
            )
        else:
            rendered.append(f"**{label}:** {value}")
    return rendered


def _test_scenario_section(
    lines: list[str], title: str, test_scenarios: list[dict[str, Any]]
) -> None:
    lines.extend([f"## {title}", ""])
    for scenario in test_scenarios:
        lines.extend(
            [
                f"### {scenario['test_scenario_id']} - {scenario['scenario_title']}",
                "",
                scenario["scenario_description"],
                "",
            ]
        )
        for case in scenario.get("test_cases", []):
            lines.extend(
                [
                    f"#### {case['test_case_id']} - {case['title']}",
                    "",
                    "```gherkin",
                    case["gherkin"],
                    "```",
                    "",
                ]
            )


def _automation_section(lines: list[str], matrix: list[dict[str, Any]]) -> None:
    lines.extend(["## Automation Candidate Matrix", ""])
    lines.append("| Test Case ID | Execution Assignment | Classification | Reason |")
    lines.append("| --- | --- | --- | --- |")
    for item in matrix:
        lines.append(
            f"| {item['test_case_id']} | {item['platform']} | "
            f"{item['classification']} | {item['reason']} |"
        )
    lines.append("")
