"""OpenAI client wrapper. External calls happen only when explicitly configured."""

from __future__ import annotations

from qa_multi_agent.llm.base import BaseLLMClient


class OpenAIClient(BaseLLMClient):
    """Thin wrapper around the OpenAI Python SDK, imported lazily."""

    def __init__(self, api_key: str, model_name: str) -> None:
        super().__init__(model_name=model_name)
        self._api_key = api_key

    def generate(self, prompt: str, system_instruction: str | None = None) -> str:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError("openai is not installed.") from exc

        client = OpenAI(api_key=self._api_key)
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})
        response = client.chat.completions.create(
            model=self.model_name,
            messages=messages,
        )
        return response.choices[0].message.content or ""
