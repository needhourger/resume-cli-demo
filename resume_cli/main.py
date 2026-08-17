import json
import logging
import sys
from pathlib import Path

import typer
from rich.panel import Panel

from resume_cli import __version__
from resume_cli.services import (
    PDFParserService,
    ResumeExtractorService,
    ResumeScorerService,
)
from resume_cli.utils import (
    ResumeCLIError,
    console,
    create_spinner,
    print_error,
    print_json_result,
    print_score_card,
    print_success,
)

app = typer.Typer(
    name="resume-cli",
    help="🤖 AI 简历解析与岗位匹配 CLI 工具",
    add_completion=False,
    no_args_is_help=True,
)


def _setup_logging(verbose: bool):
    """Setup logging level."""
    log_level = logging.DEBUG if verbose else logging.WARNING
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def _save_output(content: str, output_path: Path | None):
    """Save content to output file if specified."""
    if output_path:
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(content, encoding="utf-8")
            print_success(f"结果已成功保存至: [bold underline]{output_path}[/bold underline]")
        except Exception as e:
            print_error(f"写入输出文件失败 ({output_path})", str(e))


@app.command(name="parse")
def parse_cmd(
    pdf_path: Path = typer.Argument(..., help="待解析的 PDF 简历本地文件路径", exists=False),
    output: Path | None = typer.Option(None, "--output", "-o", help="保存解析文本的输出文件路径"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="显示详细调试日志"),
):
    """
    📄 读取本地 PDF 简历并提取文本内容。
    """
    _setup_logging(verbose)

    try:
        with create_spinner("正在读取并解析 PDF 文本..."):
            extracted_text = PDFParserService.extract_text(pdf_path)

        console.print(Panel(extracted_text, title=f"📄 [bold green]PDF 文本提取结果 ({pdf_path.name})[/bold green]", border_style="green"))

        if output:
            _save_output(extracted_text, output)

    except ResumeCLIError as e:
        print_error(e.message)
        sys.exit(1)
    except Exception as e:
        print_error("解析过程发生未知异常", str(e))
        if verbose:
            console.print_exception()
        sys.exit(1)


@app.command(name="extract")
def extract_cmd(
    pdf_path: Path = typer.Argument(..., help="待提取结构化信息的 PDF 简历路径", exists=False),
    mock: bool = typer.Option(False, "--mock", "-m", help="使用 Mock 模式演示（无需 API Key）"),
    output: Path | None = typer.Option(None, "--output", "-o", help="保存提取 JSON 的输出文件路径"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="显示详细调试日志"),
):
    """
    🧠 调用 AI 模型从简历中提取结构化信息（姓名、电话、邮箱、教育经历、技能等）。
    """
    _setup_logging(verbose)

    try:
        service = ResumeExtractorService()
        with create_spinner("正在调用 AI 模型提取简历结构化信息..."):
            resume_info = service.extract(pdf_path, mock=mock)

        result_dict = resume_info.model_dump()
        json_str = json.dumps(result_dict, ensure_ascii=False, indent=2)

        console.print("[bold cyan]✨ AI 结构化信息提取结果 (JSON):[/bold cyan]")
        print_json_result(result_dict)

        if output:
            _save_output(json_str, output)

    except ResumeCLIError as e:
        print_error(e.message)
        sys.exit(1)
    except Exception as e:
        print_error("信息提取发生未知异常", str(e))
        if verbose:
            console.print_exception()
        sys.exit(1)


@app.command(name="score")
def score_cmd(
    pdf_path: Path = typer.Argument(..., help="候选人 PDF 简历路径", exists=False),
    jd: Path = typer.Option(..., "--jd", help="岗位描述 (JD) 文本文件路径", exists=False),
    mock: bool = typer.Option(False, "--mock", "-m", help="使用 Mock 模式演示（无需 API Key）"),
    output: Path | None = typer.Option(None, "--output", "-o", help="保存评分结果 JSON 的输出文件路径"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="显示详细调试日志"),
):
    """
    🎯 输入简历与岗位描述 (JD)，调用 AI 进行综合匹配度评分与面试题拟定。
    """
    _setup_logging(verbose)

    try:
        service = ResumeScorerService()
        with create_spinner("正在结合 JD 岗位要求对简历进行 AI 匹配评分..."):
            score_result = service.score(pdf_path, jd_path=jd, mock=mock)

        result_dict = score_result.model_dump()
        json_str = json.dumps(result_dict, ensure_ascii=False, indent=2)

        # 1. Output strict JSON
        console.print("[bold cyan]📊 评分与匹配结果 (JSON):[/bold cyan]")
        print_json_result(result_dict)
        console.print()

        # 2. Render pretty visualization summary card
        print_score_card(result_dict)

        if output:
            _save_output(json_str, output)

    except ResumeCLIError as e:
        print_error(e.message)
        sys.exit(1)
    except Exception as e:
        print_error("评分过程发生未知异常", str(e))
        if verbose:
            console.print_exception()
        sys.exit(1)


def version_callback(value: bool):
    if value:
        console.print(f"[bold cyan]resume-cli[/bold cyan] version [green]{__version__}[/green]")
        raise typer.Exit()


@app.callback()
def main(
    version: bool | None = typer.Option(
        None, "--version", "-V", help="查看当前版本号", callback=version_callback, is_eager=True
    ),
):
    """
    AI 简历解析与岗位匹配工具 CLI 入口。
    """


if __name__ == "__main__":
    app()
