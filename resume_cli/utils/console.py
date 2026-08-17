import json
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text

console = Console()
err_console = Console(stderr=True)


def print_error(message: str, detail: str = ""):
    """Print a user-friendly error message to stderr."""
    text = Text()
    text.append("✖ 错误: ", style="bold red")
    text.append(message, style="red")
    if detail:
        text.append(f"\n  详情: {detail}", style="dim")
    err_console.print(Panel(text, border_style="red", expand=False))


def print_success(message: str):
    """Print success message."""
    console.print(f"[bold green]✔[/bold green] {message}")


def print_info(message: str):
    """Print informational message."""
    console.print(f"[bold blue]ℹ[/bold blue] {message}")


def print_json_result(data: Any):
    """Pretty-print JSON data with syntax highlighting."""
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except Exception:
            pass

    if isinstance(data, (dict, list)):
        json_str = json.dumps(data, ensure_ascii=False, indent=2)
    else:
        json_str = str(data)

    syntax = Syntax(json_str, "json", theme="monokai", word_wrap=True)
    console.print(syntax)


def print_score_card(score_data: dict[str, Any]):
    """Print an attractive summary table and card for score results."""
    table = Table(title="📊 JD 匹配评分结果", show_header=True, header_style="bold magenta")
    table.add_column("评估维度", style="cyan", justify="left")
    table.add_column("得分", justify="center")
    table.add_column("评级", justify="center")

    def get_rating(score: int) -> str:
        if score >= 85:
            return "[bold green]优秀 (A)[/bold green]"
        elif score >= 70:
            return "[bold yellow]良好 (B)[/bold yellow]"
        elif score >= 60:
            return "[bold blue]合格 (C)[/bold blue]"
        return "[bold red]不匹配 (D)[/bold red]"

    table.add_row("综合得分 (Overall)", f"[bold]{score_data.get('overall_score', 0)}[/bold]", get_rating(score_data.get('overall_score', 0)))
    table.add_row("技能匹配 (Skill)", str(score_data.get('skill_score', 0)), get_rating(score_data.get('skill_score', 0)))
    table.add_row("经历匹配 (Experience)", str(score_data.get('experience_score', 0)), get_rating(score_data.get('experience_score', 0)))
    table.add_row("学历匹配 (Education)", str(score_data.get('education_score', 0)), get_rating(score_data.get('education_score', 0)))

    console.print(table)
    console.print()

    # Print Comment
    comment_panel = Panel(
        score_data.get("comment", ""),
        title="[bold yellow]📝 综合评价[/bold yellow]",
        border_style="yellow"
    )
    console.print(comment_panel)
    console.print()

    # Print Interview Questions
    questions = score_data.get("interview_questions", [])
    if questions:
        q_text = "\n".join([f"[bold cyan]{i+1}.[/bold cyan] {q}" for i, q in enumerate(questions)])
        q_panel = Panel(
            q_text,
            title="[bold cyan]💡 推荐面试提问[/bold cyan]",
            border_style="cyan"
        )
        console.print(q_panel)


def create_spinner(status_text: str):
    """Create a rich spinner status context."""
    return console.status(f"[bold cyan]{status_text}[/bold cyan]", spinner="dots")
