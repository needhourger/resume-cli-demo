from pathlib import Path

from pydantic import ValidationError

from resume_cli.llm import (
    JD_SCORE_SYSTEM_PROMPT,
    JD_SCORE_USER_TEMPLATE,
    BaseLLMProvider,
    get_llm_provider,
)
from resume_cli.schemas.score import ScoreResult
from resume_cli.services.pdf_parser import PDFParserService
from resume_cli.utils.exceptions import (
    JDEmptyError,
    JDNotFoundError,
    SchemaValidationError,
)


class ResumeScorerService:
    """Service responsible for scoring candidate resume against Job Description (JD)."""

    def __init__(self, provider: BaseLLMProvider | None = None):
        self.provider = provider

    def _read_jd_file(self, jd_path: str | Path) -> str:
        """Read and validate JD text file."""
        path = Path(jd_path)
        if not path.exists() or not path.is_file():
            raise JDNotFoundError(str(path))

        try:
            content = path.read_text(encoding="utf-8").strip()
        except UnicodeDecodeError:
            try:
                content = path.read_text(encoding="gbk").strip()
            except Exception as e:
                raise JDNotFoundError(f"读取 JD 文件编码失败 ({e!s}): {path!s}")
        except Exception as e:
            raise JDNotFoundError(f"读取 JD 文件失败 ({e!s}): {path!s}")

        if not content:
            raise JDEmptyError(str(path))

        return content

    def score(
        self,
        pdf_path: str | Path,
        jd_path: str | Path,
        mock: bool = False,
    ) -> ScoreResult:
        """Score candidate resume against job description.
        
        Args:
            pdf_path: Path to resume PDF file.
            jd_path: Path to JD text file.
            mock: Whether to force mock provider.
            
        Returns:
            Validated ScoreResult object.
        """
        # 1. Read & validate JD text
        jd_text = self._read_jd_file(jd_path)

        # 2. Extract resume text from PDF
        resume_text = PDFParserService.extract_text(pdf_path)

        # 3. Get LLM provider
        provider = self.provider or get_llm_provider(mock=mock)

        # 4. Build prompt
        prompt = JD_SCORE_USER_TEMPLATE.format(
            jd_text=jd_text,
            resume_text=resume_text,
        )

        # 5. Call LLM
        json_data = provider.generate_json(
            prompt=prompt,
            system_prompt=JD_SCORE_SYSTEM_PROMPT,
        )

        # 6. Validate result
        try:
            score_result = ScoreResult.model_validate(json_data)
            return score_result
        except ValidationError as e:
            raise SchemaValidationError(f"评分数据模型验证失败: {e!s}")
