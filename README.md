# 🤖 AI 简历解析与岗位匹配 CLI 工具 (`resume-cli`)

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![uv](https://img.shields.io/badge/managed%20by-uv-purple.svg)](https://github.com/astral-sh/uv)
[![Code Style](https://img.shields.io/badge/code%20style-ruff-black.svg)](https://github.com/astral-sh/ruff)
[![Tests](https://img.shields.io/badge/tests-pytest-green.svg)](https://pytest.org/)

一款专为全栈工程与招聘场景设计的高性能、生产级 CLI 工具。支持本地 PDF 简历解析、基于大模型（LLM）的结构化信息提取以及针对岗位描述（JD）的智能匹配评分与面试题生成。

---

## 🌟 核心特性

- **📄 健壮的 PDF 文本解析**：支持本地 PDF 文本提取，内置 4 层安全防御（文件存在性校验、PDF 后缀与 `%PDF-` 魔数检查、加密/损坏拦截、扫描件空内容识别）。
- **🧠 AI 结构化信息提取**：一键提取候选人姓名、电话、邮箱、城市、学历经历与技能清单，输出严格符合 Pydantic Schema 的 JSON。
- **🎯 智能 JD 匹配与评分**：支持多维度打分（综合/技能/经历/学历，0-100 分）、理由陈述及针对性面试问题生成。
- **🛠️ 极佳的开发者体验 (DX)**：
  - **无需 API Key 即可完整演示**：内置智能 `--mock` 模式，秒级生成逼真拟真数据；
  - **终端富文本美化**：基于 `Rich` 呈现加载动画（Spinner）、彩色语法高亮及可视化评分卡片；
  - **健壮容错与自愈**：内置 JSON 修复流水线（Markdown 代码块提取、尾随逗号清洗、异常捕获转换）；
  - **优雅的文件导出**：所有子命令均支持 `-o / --output` 导出结果到文件。

---

## 📐 分层架构设计

项目遵循 **整洁架构（Clean Architecture）** 与关注点分离原则：

```text
┌──────────────────────────────────────────────────────────────┐
│                  CLI 表现层 (Typer + Rich)                    │
│   resume-cli parse | resume-cli extract | resume-cli score   │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│                    业务服务层 (Services)                      │
│  - PDFParserService       : 文件校验、PDF 文本解析与清洗     │
│  - ResumeExtractorService : 简历信息抽取与 Schema 校验       │
│  - ResumeScorerService    : JD 匹配、维度评分与面试题拟定     │
└──────────────────────┬───────────────────────┬───────────────┘
                       │                       │
                       ▼                       ▼
┌──────────────────────────────┐     ┌─────────────────────────┐
│     领域模型层 (Pydantic V2)   │     │   LLM 基础设施与适配器  │
│  - ResumeInfo                │     │  - BaseLLMProvider (ABC)│
│  - EducationItem             │     │  - OpenAIProvider       │
│  - ScoreResult               │     │  - MockLLMProvider      │
└──────────────────────────────┘     │  - JSONRepair / Parser  │
                                     └─────────────────────────┘
```

---

## 🚀 快速上手 (Quick Start)

本项目推荐使用现代 Python 包管理器 [`uv`](https://github.com/astral-sh/uv)。

### 1. 环境安装

```bash
# 方式 1：使用 Makefile 一键安装依赖
make install

# 方式 2：使用 uv 手动同步
uv sync --extra dev
```

### 2. 一键运行全流程 Demo (Mock 模式，无需 API Key)

```bash
make demo
```

---

## 💻 命令行使用手册

### 1. 简历文本解析 (`parse`)

读取本地 PDF 简历并提取文本内容：

```bash
# 基础解析
uv run resume-cli parse examples/sample_resume.pdf

# 提取并保存文本到文件 (-o / --output)
uv run resume-cli parse examples/sample_resume.pdf -o output/parsed_resume.txt
```

### 2. AI 结构化信息提取 (`extract`)

从简历中抽取规范化 JSON 字段：

```bash
# 使用 Mock 模式运行（离线秒级返回）
uv run resume-cli extract examples/sample_resume.pdf --mock

# 连接真实 AI 模型（读取 .env 中的配置）
uv run resume-cli extract examples/sample_resume.pdf -o output/resume_info.json
```

**输出字段示例**：
```json
{
  "name": "张三",
  "phone": "13800138000",
  "email": "zhangsan@example.com",
  "city": "北京",
  "education": [
    {
      "school": "北京航空航天大学",
      "major": "计算机科学与技术",
      "degree": "硕士",
      "graduation_time": "2024.06"
    }
  ],
  "skills": ["Python", "Golang", "Docker", "FastAPI", "React"]
}
```

### 3. JD 匹配评分 (`score`)

输入简历和岗位描述文件（JD），进行综合打分与面试题生成：

```bash
# 使用 Mock 模式
uv run resume-cli score examples/sample_resume.pdf --jd examples/sample_jd.txt --mock

# 导出评分结果到 JSON 文件
uv run resume-cli score examples/sample_resume.pdf --jd examples/sample_jd.txt --mock -o output/score_result.json
```

**输出格式示例**：
```json
{
  "overall_score": 85,
  "skill_score": 88,
  "experience_score": 82,
  "education_score": 85,
  "comment": "候选人全栈工程基础扎实，精通 Python 与现代前后端技术栈，具备良好的系统架构与文件处理能力，与目标岗位契合度较高。",
  "interview_questions": [
    "请介绍一个你主导过的复杂全栈或 CLI 工具项目及其架构设计难点？",
    "如果 AI 模型返回了非标准的畸形 JSON，你在工程上采取了哪些容错与自动修复策略？"
  ]
}
```

---

## ⚙️ 大模型配置 (可选)

如需调用真实 AI 服务，请复制配置文件并在 `.env` 中填入你的 Key（兼容 OpenAI / DeepSeek / 通义千问 / Ollama 等任意 OpenAI 兼容接口）：

```bash
cp .env.example .env
```

`.env` 示例配置：
```ini
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

---

## 🧪 自动化测试与代码质量

项目中包含了完整的单元测试与集成测试，覆盖异常分支、JSON 修复流水线、Pydantic 校验和 CLI 端到端交互：

```bash
# 运行完整测试套件
make test

# 或直接运行 pytest
uv run pytest -v

# 运行代码规范检查
make lint
```

---

## 📂 项目结构概览

```text
resume-cli/
├── pyproject.toml              # 项目依赖与打包配置 (PEP 621)
├── Makefile                    # 统一的任务执行器 (install, test, demo, clean)
├── README.md                   # 项目工程文档
├── .env.example                # 环境变量模版
├── examples/                   # 示例文件与生成脚本
│   ├── generate_samples.py     # 自动化测试 PDF 生成器
│   ├── sample_resume.pdf       # 示例简历 PDF
│   └── sample_jd.txt           # 示例 JD 文本
├── resume_cli/                 # 核心模块
│   ├── config.py               # 环境与配置管理
│   ├── main.py                 # CLI 入口与命令注册
│   ├── schemas/                # Pydantic 强类型领域模型
│   ├── services/               # PDF 解析 / 提取 / 评分业务逻辑
│   ├── llm/                    # OpenAI 适配器 / Mock 驱动 / JSON 自动修复
│   └── utils/                  # Rich 美化输出与自定义异常体系
└── tests/                      # 自动化测试用例
```

---

## 🏆 加分项实现清单

- [x] **`--output` 支持**：所有命令均支持保存到指定文件路径，自动创建父级目录。
- [x] **`--mock` 模式**：内置离线 Mock 引擎，评委无需配置 API Key 即可秒级验证全部功能。
- [x] **JSON 自动修复与容错**：支持从 Markdown 标记提取、尾随逗号清理、类型自动修正。
- [x] **日志与调试输出**：支持 `-v / --verbose` 开启 debug 级别日志。
- [x] **现代化依赖与任务管理**：采用 `uv` 与简洁清晰的 `Makefile`。
- [x] **高覆盖率测试**：包含异常边界、Schema 约束及 CLI 命令调用的端到端测试。
