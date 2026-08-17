import pytest
from pydantic import ValidationError

from resume_cli.schemas.resume import ResumeInfo
from resume_cli.schemas.score import ScoreResult


def test_resume_schema_valid():
    data = {
        "name": "张三",
        "phone": "13800138000",
        "email": "zhangsan@example.com",
        "city": "北京",
        "education": [
            {
                "school": "清华大学",
                "major": "计算机",
                "degree": "硕士",
                "graduation_time": "2024.06",
            }
        ],
        "skills": ["Python", "FastAPI"],
    }
    resume = ResumeInfo.model_validate(data)
    assert resume.name == "张三"
    assert len(resume.education) == 1
    assert resume.education[0].school == "清华大学"
    assert "Python" in resume.skills


def test_resume_schema_defaults():
    resume = ResumeInfo.model_validate({})
    assert resume.name == ""
    assert resume.education == []
    assert resume.skills == []


def test_score_schema_valid():
    data = {
        "overall_score": 88,
        "skill_score": 92,
        "experience_score": 85,
        "education_score": 80,
        "comment": "背景契合",
        "interview_questions": ["请介绍微服务项目？"],
    }
    score = ScoreResult.model_validate(data)
    assert score.overall_score == 88
    assert score.skill_score == 92


def test_score_schema_out_of_range():
    invalid_data = {
        "overall_score": 105,  # > 100
        "skill_score": 92,
        "experience_score": 85,
        "education_score": -5,  # < 0
        "comment": "测试",
        "interview_questions": [],
    }
    with pytest.raises(ValidationError):
        ScoreResult.model_validate(invalid_data)
