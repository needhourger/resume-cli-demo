from typing import Any

from openai import OpenAI, OpenAIError
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from resume_cli.config import settings
from resume_cli.llm.base import BaseLLMProvider
from resume_cli.llm.json_parser import clean_and_parse_json
from resume_cli.utils.exceptions import LLMCallError


class OpenAIProvider(BaseLLMProvider):
    """LLM Provider supporting OpenAI and any OpenAI-compatible endpoints."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
    ):
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.base_url = base_url or settings.OPENAI_BASE_URL
        self.model = model or settings.OPENAI_MODEL

        if not self.api_key:
            raise LLMCallError(
                "未检测到 OPENAI_API_KEY。请在环境变量、.env 文件中设置，或使用 --mock 模式进行演示。"
            )

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=60.0,
        )

    @retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(OpenAIError),
    )
    def _call_api(self, messages: list) -> str:
        """Call OpenAI API with retry logic."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.2,
            )
            content = response.choices[0].message.content
            if not content:
                raise LLMCallError("AI 模型返回了空内容")
            return content
        except OpenAIError as e:
            raise e
        except Exception as e:
            raise LLMCallError(f"请求发生未知异常: {e!s}")

    def generate_json(
        self,
        prompt: str,
        system_prompt: str | None = None,
    ) -> dict[str, Any]:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            raw_text = self._call_api(messages)
        except OpenAIError as e:
            raise LLMCallError(f"OpenAI API 错误: {e!s}")

        return clean_and_parse_json(raw_text)
