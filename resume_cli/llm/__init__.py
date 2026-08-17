from resume_cli.config import settings
from resume_cli.llm.base import BaseLLMProvider
from resume_cli.llm.json_parser import (
    clean_and_parse_json,
    extract_json_str,
    repair_json_string,
)
from resume_cli.llm.mock_provider import MockLLMProvider
from resume_cli.llm.openai_provider import OpenAIProvider
from resume_cli.llm.prompts import (
    JD_SCORE_SYSTEM_PROMPT,
    JD_SCORE_USER_TEMPLATE,
    RESUME_EXTRACT_SYSTEM_PROMPT,
    RESUME_EXTRACT_USER_TEMPLATE,
)


def get_llm_provider(
    mock: bool = False,
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
) -> BaseLLMProvider:
    """Factory function to obtain appropriate LLM provider."""
    # If mock flag is explicitly set or no API key is available, default to MockLLMProvider
    has_key = bool(api_key or settings.OPENAI_API_KEY)
    if mock or not has_key:
        return MockLLMProvider()
    return OpenAIProvider(api_key=api_key, base_url=base_url, model=model)


__all__ = [
    "JD_SCORE_SYSTEM_PROMPT",
    "JD_SCORE_USER_TEMPLATE",
    "RESUME_EXTRACT_SYSTEM_PROMPT",
    "RESUME_EXTRACT_USER_TEMPLATE",
    "BaseLLMProvider",
    "MockLLMProvider",
    "OpenAIProvider",
    "clean_and_parse_json",
    "extract_json_str",
    "get_llm_provider",
    "repair_json_string",
]
