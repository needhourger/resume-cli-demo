from pathlib import Path

from pydantic import ValidationError

from resume_cli.llm import (
    RESUME_EXTRACT_SYSTEM_PROMPT,
    RESUME_EXTRACT_USER_TEMPLATE,
    BaseLLMProvider,
    get_llm_provider,
)
from resume_cli.schemas.resume import ResumeInfo
from resume_cli.services.pdf_parser import PDFParserService
from resume_cli.utils.exceptions import SchemaValidationError


class ResumeExtractorService:
    """Service responsible for extracting structured candidate information from resume PDF."""

    def __init__(self, provider: BaseLLMProvider | None = None):
        self.provider = provider

    def extract(
        self,
        pdf_path: str | Path,
        mock: bool = False,
    ) -> ResumeInfo:
        """Extract structured resume information.
        
        Args:
            pdf_path: Path to the candidate's PDF resume.
            mock: Whether to force mock provider.
            
        Returns:
            Validated ResumeInfo object.
        """
        # 1. Extract raw text from PDF
        raw_text = PDFParserService.extract_text(pdf_path)

        # 2. Get LLM provider
        provider = self.provider or get_llm_provider(mock=mock)

        # 3. Build prompt
        prompt = RESUME_EXTRACT_USER_TEMPLATE.format(resume_text=raw_text)

        # 4. Generate JSON from LLM
        json_data = provider.generate_json(
            prompt=prompt,
            system_prompt=RESUME_EXTRACT_SYSTEM_PROMPT,
        )

        # 5. Validate against Pydantic schema
        try:
            resume_info = ResumeInfo.model_validate(json_data)
            return resume_info
        except ValidationError as e:
            raise SchemaValidationError(f"简历数据模型验证失败: {e!s}")
