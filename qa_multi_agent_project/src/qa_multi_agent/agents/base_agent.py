"""Base class for local ADK-compatible agent concepts."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod

from qa_multi_agent.llm.base import BaseLLMClient
from qa_multi_agent.models import AgentContext, AgentResult, utc_now_iso


class BaseAgent(ABC):
    """Small local agent abstraction inspired by ADK Agent concepts."""

    def __init__(
        self, name: str, llm_client: BaseLLMClient, logger: logging.Logger
    ) -> None:
        self.name = name
        self.llm_client = llm_client
        self.logger = logger

    def run(self, context: AgentContext) -> AgentResult:
        """Execute the agent with structured logging and error capture."""
        started_at = utc_now_iso()
        self.logger.info("Agent start: %s", self.name)
        errors: list[str] = []
        try:
            output = self._run(context)
        except Exception as exc:
            output = {}
            errors.append(str(exc))
            self.logger.exception("Agent error: %s", self.name)
        ended_at = utc_now_iso()
        self.logger.info("Agent end: %s", self.name)
        return AgentResult(
            agent_name=self.name,
            output=output,
            started_at=started_at,
            ended_at=ended_at,
            errors=errors,
        )

    @abstractmethod
    def _run(self, context: AgentContext) -> dict:
        """Run agent-specific logic."""
