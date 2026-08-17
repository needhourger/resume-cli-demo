from abc import ABC, abstractmethod
from typing import Any


class BaseLLMProvider(ABC):
    """Abstract Base Class for LLM Providers."""

    @abstractmethod
    def generate_json(
        self,
        prompt: str,
        system_prompt: str | None = None,
    ) -> dict[str, Any]:
        """Generate structured JSON response from LLM given prompt and system instructions.
        
        Args:
            prompt: User prompt content.
            system_prompt: Optional system instruction prompt.
            
        Returns:
            Parsed python dictionary.
            
        Raises:
            LLMCallError: When LLM request fails.
            JSONParseError: When LLM response cannot be parsed as valid JSON.
        """
