import re
from typing import Any

from resume_cli.llm.base import BaseLLMProvider


class MockLLMProvider(BaseLLMProvider):
    """Mock LLM Provider for local demonstration and automated testing without real API Keys."""

    def generate_json(
        self,
        prompt: str,
        system_prompt: str | None = None,
    ) -> dict[str, Any]:
        prompt_lower = prompt.lower()

        # Check whether this is a score task or extract task
        if "jd" in prompt_lower or "岗位" in prompt or "匹配" in prompt:
            return self._mock_score_result(prompt)
        else:
            return self._mock_extract_result(prompt)

    def _mock_extract_result(self, prompt: str) -> dict[str, Any]:
        # Extract keywords from prompt if present
        skills = []
        for kw in ["Python", "Golang", "Docker", "FastAPI", "React", "Vue", "PostgreSQL", "Redis", "Git", "Kubernetes", "Linux", "Typer", "Pydantic"]:
            if kw.lower() in prompt.lower():
                skills.append(kw)
        
        if not skills:
            skills = ["Python", "FastAPI", "Docker", "PostgreSQL", "Git"]

        # Simple heuristic extraction for mock realism
        name = "张三"
        phone = "13800138000"
        email = "zhangsan@example.com"
        city = "北京"

        phone_match = re.search(r"1[3-9]\d{9}", prompt)
        if phone_match:
            phone = phone_match.group(0)

        email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", prompt)
        if email_match:
            email = email_match.group(0)

        return {
            "name": name,
            "phone": phone,
            "email": email,
            "city": city,
            "education": [
                {
                    "school": "北京航空航天大学",
                    "major": "计算机科学与技术",
                    "degree": "硕士",
                    "graduation_time": "2024.06"
                },
                {
                    "school": "北京航空航天大学",
                    "major": "软件工程",
                    "degree": "学士",
                    "graduation_time": "2021.06"
                }
            ],
            "skills": skills
        }

    def _mock_score_result(self, prompt: str) -> dict[str, Any]:
        # Generate realistic score based on prompt
        return {
            "overall_score": 85,
            "skill_score": 88,
            "experience_score": 82,
            "education_score": 85,
            "comment": "候选人全栈工程基础扎实，精通 Python 与现代前后端技术栈，具备良好的系统架构与文件处理能力，与目标岗位契合度较高。",
            "interview_questions": [
                "请介绍一个你主导过的复杂全栈或 CLI 工具项目及其架构设计难点？",
                "在处理大规模 PDF 文件解析时，你会如何处理超时、异常字符及扫描件 OCR 的边界情况？",
                "如果 AI 模型返回了非标准的畸形 JSON，你在工程上采取了哪些容错与自动修复策略？"
            ]
        }
