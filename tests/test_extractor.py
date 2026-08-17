import pytest

from examples.generate_samples import create_standard_pdf
from resume_cli.llm.mock_provider import MockLLMProvider
from resume_cli.services.extractor import ResumeExtractorService


@pytest.fixture
def sample_pdf(tmp_path):
    fn = tmp_path / "resume.pdf"
    create_standard_pdf(fn, "Zhang San\nPhone: 13800138000\nSkills: Python, Golang, Docker")
    return fn


def test_extractor_with_mock_provider(sample_pdf):
    service = ResumeExtractorService(provider=MockLLMProvider())
    result = service.extract(sample_pdf)
    
    assert result.name != ""
    assert result.phone != ""
    assert "Python" in result.skills
    assert len(result.education) >= 1


def test_extractor_with_mock_flag(sample_pdf):
    service = ResumeExtractorService()
    result = service.extract(sample_pdf, mock=True)
    assert result.name != ""
    assert len(result.skills) > 0
