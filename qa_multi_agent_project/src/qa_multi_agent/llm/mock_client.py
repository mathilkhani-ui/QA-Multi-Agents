"""Deterministic mock LLM client used by default."""

from __future__ import annotations

from qa_multi_agent.llm.base import BaseLLMClient


class MockLLMClient(BaseLLMClient):
    """Mock client that keeps the MVP runnable without API keys."""

    def generate(self, prompt: str, system_instruction: str | None = None) -> str:
        summary = prompt.replace("\n", " ").strip()[:180]
        return f"Mock response for {self.model_name}: {summary}"
