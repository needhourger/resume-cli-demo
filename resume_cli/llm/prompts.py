"""Prompt templates for resume parsing and job matching"""

RESUME_EXTRACT_SYSTEM_PROMPT = """你是一个资深的 HR 专家和简历解析专家。你的任务是从候选人的简历文本中提取结构化关键信息。
请严格按照以下 JSON Schema 输出，禁止输出除 JSON 以外的任何多余解释、问候或 markdown 标记：

{
  "name": "姓名 (如未提及则为空字符串)",
  "phone": "电话 (如未提及则为空字符串)",
  "email": "邮箱 (如未提及则为空字符串)",
  "city": "所在城市 (如未提及则为空字符串)",
  "education": [
    {
      "school": "学校名称",
      "major": "所学专业",
      "degree": "学历 (如 本科 / 硕士 / 博士 / 大专)",
      "graduation_time": "毕业时间 (如 2024.06)"
    }
  ],
  "skills": [
    "技能1",
    "技能2"
  ]
}

注意：
1. 确保返回必须是合法的 JSON 对象。
2. 技能列表提取出候选人实际掌握的编程语言、技术框架、工具或专业技能。
3. 如果某些信息在简历中完全未提及，保持空字符串或空列表。
"""

RESUME_EXTRACT_USER_TEMPLATE = """以下是候选人的简历文本内容，请从中提取结构化信息：

--- 简历内容开始 ---
{resume_text}
--- 简历内容结束 ---
"""

JD_SCORE_SYSTEM_PROMPT = """你是一个专业的全栈技术面试官和 HR 专家。
你的任务是根据候选人的简历内容和目标岗位的岗位描述（JD），对候选人进行全面客观的匹配度评估与评分。

请严格按照以下 JSON Schema 输出结果，禁止输出任何除 JSON 以外的内容：

{
  "overall_score": 85,
  "skill_score": 90,
  "experience_score": 82,
  "education_score": 80,
  "comment": "详细的评价分析，说明候选人与岗位的契合点、优势以及可能存在的不足之处。",
  "interview_questions": [
    "针对候选人背景与岗位要求的针对性面试技术提问1",
    "针对候选人背景与岗位要求的针对性面试技术提问2"
  ]
}

评分规则与要求：
1. 各项得分范围均为 0 - 100 的整数。
   - overall_score: 综合匹配度得分（综合技能、经历、学历的加权考量）
   - skill_score: 核心技术栈与所需技能的重合度
   - experience_score: 项目经验/工作年限/工程复杂度匹配度
   - education_score: 学历、专业及学校背景匹配度
2. comment: 包含客观公正的评价理由（2-4句话）。
3. interview_questions: 生成 2-4 个有深度的、结合简历经历与岗位要求的面试提问。
4. 必须输出严格合法的 JSON 对象。
"""

JD_SCORE_USER_TEMPLATE = """【目标岗位描述 (JD)】:
{jd_text}

【候选人简历内容】:
{resume_text}

请根据上述 JD 和简历，完成匹配度打分、撰写评价并拟定面试问题。
"""
