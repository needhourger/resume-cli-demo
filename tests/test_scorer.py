import pytest

from examples.generate_samples import create_standard_pdf
from resume_cli.llm.mock_provider import MockLLMProvider
from resume_cli.services.scorer import ResumeScorerService
from resume_cli.utils.exceptions import JDEmptyError, JDNotFoundError


@pytest.fixture
def sample_pdf(tmp_path):
    fn = tmp_path / "resume.pdf"
    create_standard_pdf(fn, "Zhang San\nSkills: Python, Docker, FastAPI")
    return fn


@pytest.fixture
def sample_jd(tmp_path):
    fn = tmp_path / "jd.txt"
    fn.write_text("职位：全栈工程师\n要求：精通 Python, Docker", encoding="utf-8")
    return fn


def test_scorer_success(sample_pdf, sample_jd):
    service = ResumeScorerService(provider=MockLLMProvider())
    result = service.score(sample_pdf, sample_jd)

    assert 0 <= result.overall_score <= 100
    assert 0 <= result.skill_score <= 100
    assert 0 <= result.experience_score <= 100
    assert 0 <= result.education_score <= 100
    assert len(result.comment) > 0
    assert len(result.interview_questions) >= 1


def test_scorer_jd_not_found(sample_pdf, tmp_path):
    service = ResumeScorerService(provider=MockLLMProvider())
    non_existent_jd = tmp_path / "non_existent_jd.txt"
    with pytest.raises(JDNotFoundError):
        service.score(sample_pdf, non_existent_jd)


def test_scorer_jd_empty(sample_pdf, tmp_path):
    service = ResumeScorerService(provider=MockLLMProvider())
    empty_jd = tmp_path / "empty_jd.txt"
    empty_jd.write_text("   ", encoding="utf-8")
    with pytest.raises(JDEmptyError):
        service.score(sample_pdf, empty_jd)
