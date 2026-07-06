"""Requirement Analysis Agent."""

from __future__ import annotations

from qa_multi_agent.agents.base_agent import BaseAgent
from qa_multi_agent.models import AgentContext
from qa_multi_agent.tools.requirement_tools import parse_requirement_text


class RequirementAnalysisAgent(BaseAgent):
    """Extract feature, business, platform, validation, risk, and question details."""

    def _run(self, context: AgentContext) -> dict:
        return parse_requirement_text(context.requirement_text)
