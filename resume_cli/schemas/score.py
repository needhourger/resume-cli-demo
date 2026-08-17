
from pydantic import BaseModel, Field


class ScoreResult(BaseModel):
    overall_score: int = Field(ge=0, le=100, description="综合匹配度得分 (0-100)")
    skill_score: int = Field(ge=0, le=100, description="技能匹配度得分 (0-100)")
    experience_score: int = Field(ge=0, le=100, description="项目/工作经历匹配度得分 (0-100)")
    education_score: int = Field(ge=0, le=100, description="学历背景匹配度得分 (0-100)")
    comment: str = Field(description="综合评价理由与匹配度分析")
    interview_questions: list[str] = Field(default_factory=list, description="根据简历和JD生成的推荐面试问题")
