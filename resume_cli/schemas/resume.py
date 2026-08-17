
from pydantic import BaseModel, Field


class EducationItem(BaseModel):
    school: str = Field(default="", description="学校名称")
    major: str = Field(default="", description="专业")
    degree: str = Field(default="", description="学历（如本科、硕士）")
    graduation_time: str = Field(default="", description="毕业时间（如 2024.06）")


class ResumeInfo(BaseModel):
    name: str = Field(default="", description="姓名")
    phone: str = Field(default="", description="电话号码")
    email: str = Field(default="", description="电子邮箱")
    city: str = Field(default="", description="所在城市")
    education: list[EducationItem] = Field(default_factory=list, description="教育经历列表")
    skills: list[str] = Field(default_factory=list, description="掌握的专业技能列表")
