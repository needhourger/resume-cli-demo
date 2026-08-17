import json

import pytest
from typer.testing import CliRunner

from examples.generate_samples import create_standard_pdf
from resume_cli.main import app

runner = CliRunner()


@pytest.fixture(scope="module")
def resume_pdf(tmp_path_factory):
    fn = tmp_path_factory.mktemp("cli_test") / "resume.pdf"
    create_standard_pdf(fn, "Zhang San\nPhone: 13800138000\nSkills: Python, FastAPI")
    return fn


@pytest.fixture(scope="module")
def jd_txt(tmp_path_factory):
    fn = tmp_path_factory.mktemp("cli_test") / "jd.txt"
    fn.write_text("职位要求：Python, FastAPI, 全栈", encoding="utf-8")
    return fn


def test_cli_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "AI 简历解析与岗位匹配 CLI 工具" in result.output
    assert "parse" in result.output
    assert "extract" in result.output
    assert "score" in result.output


def test_cli_parse_command(resume_pdf, tmp_path):
    out_file = tmp_path / "parsed.txt"
    result = runner.invoke(app, ["parse", str(resume_pdf), "-o", str(out_file)])
    assert result.exit_code == 0
    assert "Zhang San" in result.output
    assert out_file.exists()
    assert "Zhang San" in out_file.read_text(encoding="utf-8")


def test_cli_extract_command(resume_pdf, tmp_path):
    out_file = tmp_path / "extracted.json"
    result = runner.invoke(app, ["extract", str(resume_pdf), "--mock", "-o", str(out_file)])
    assert result.exit_code == 0
    assert "AI 结构化信息提取结果" in result.output
    assert out_file.exists()
    
    saved_data = json.loads(out_file.read_text(encoding="utf-8"))
    assert "name" in saved_data
    assert "skills" in saved_data


def test_cli_score_command(resume_pdf, jd_txt, tmp_path):
    out_file = tmp_path / "score.json"
    result = runner.invoke(
        app,
        ["score", str(resume_pdf), "--jd", str(jd_txt), "--mock", "-o", str(out_file)],
    )
    assert result.exit_code == 0
    assert "评分与匹配结果" in result.output
    assert out_file.exists()

    saved_data = json.loads(out_file.read_text(encoding="utf-8"))
    assert "overall_score" in saved_data
    assert "comment" in saved_data
    assert "interview_questions" in saved_data


def test_cli_error_handling(tmp_path):
    # Non-existent PDF
    non_existent = tmp_path / "none.pdf"
    result = runner.invoke(app, ["parse", str(non_existent)])
    assert result.exit_code != 0
    assert "PDF 文件不存在" in result.output
