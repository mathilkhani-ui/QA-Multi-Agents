"""Gemini client wrapper. External calls happen only when explicitly configured."""

from __future__ import annotations

from qa_multi_agent.llm.base import BaseLLMClient


class GeminiClient(BaseLLMClient):
    """Thin wrapper around google-generativeai, imported lazily."""

    def __init__(self, api_key: str, model_name: str) -> None:
        super().__init__(model_name=model_name)
        self._api_key = api_key

    def generate(self, prompt: str, system_instruction: str | None = None) -> str:
        try:
            import google.generativeai as genai
        except ImportError as exc:
            raise RuntimeError("google-generativeai is not installed.") from exc

        genai.configure(api_key=self._api_key)
        model = genai.GenerativeModel(
            self.model_name,
            system_instruction=system_instruction,
        )
        response = model.generate_content(prompt)
        return getattr(response, "text", "") or ""
