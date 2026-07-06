"""LLM provider factory."""

from qa_multi_agent.config import Settings
from qa_multi_agent.llm.base import BaseLLMClient
from qa_multi_agent.llm.gemini_client import GeminiClient
from qa_multi_agent.llm.mock_client import MockLLMClient
from qa_multi_agent.llm.openai_client import OpenAIClient


def create_llm_client(settings: Settings) -> BaseLLMClient:
    """Create the configured LLM client, falling back to mock when unavailable."""
    if settings.llm_provider == "gemini" and settings.google_api_key:
        return GeminiClient(
            api_key=settings.google_api_key, model_name=settings.model_name
        )
    if settings.llm_provider == "openai" and settings.openai_api_key:
        return OpenAIClient(
            api_key=settings.openai_api_key, model_name=settings.model_name
        )
    return MockLLMClient(model_name=settings.model_name)
