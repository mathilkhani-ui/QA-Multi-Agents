from qa_multi_agent.agents.qa_lead_agent import root_agent


def test_root_agent_metadata_shape() -> None:
    assert root_agent.model == "gemini-2.5-flash"
    assert root_agent.name == "qa_lead_agent"
    assert "QA Lead Agent" in root_agent.instruction
    assert "Android Test Execution" in root_agent.instruction
    assert "Android Test Agent" not in root_agent.instruction
    assert {tool.name for tool in root_agent.tools} >= {
        "parse_requirement_text",
        "render_markdown_report",
        "create_xray_test_execution_draft",
        "request_human_approval",
    }
