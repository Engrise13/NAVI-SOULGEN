from pyfiglet import Figlet
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel

from model_data import OutputSchema

APP_NAME = "NAVI SOULGEN"


def print_banner(console: Console) -> None:
    console.clear()
    header = f"{APP_NAME}\n"
    # the panel uses two columns on each side for its border and padding
    available_width = console.width - 4
    for font in ("ansi_shadow", "standard"):
        art = Figlet(font=font, width=100).renderText(APP_NAME)
        widest_line = max(len(line) for line in art.splitlines())
        if widest_line <= available_width:
            header = art
            break

    start_text = (
        f"\n[bold green]{header}[/]\n"
        "system prompt generator for LLMs\n"
        "share a personality as a token (244m+ trait combinations)\n"
        "[bold magenta]personality parts:[/]\n"
        "- [bold green]soul[/]       personality, tone, and attitude\n"
        "- [bold green]speech[/]     delivery style and phrasing\n"
        "- [bold green]mind[/]       logic, reasoning, and initiative\n"
    )
    banner = Panel(start_text, title=f"{APP_NAME} v1.0", border_style="bold green")
    console.print(banner)


def print_analysis(console: Console, result: OutputSchema, language: str) -> None:
    if language == "en":
        vibe_label, strength_label, weakness_label = "vibe", "strength", "weakness"
    else:
        vibe_label, strength_label, weakness_label = (
            "вайб",
            "сильная сторона",
            "слабая сторона",
        )

    result_text = (
        f"\n• [bold green]{vibe_label}:[/] {escape(result.vibe)}"
        f"\n• [bold green]{strength_label}:[/] {escape(result.strength)}"
        f"\n• [bold green]{weakness_label}:[/] {escape(result.weakness)}\n"
    )
    analysis_panel = Panel(
        result_text, title=escape(result.archetype), border_style="bold green"
    )
    console.print(analysis_panel)
