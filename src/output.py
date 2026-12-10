import pyperclip
from pyfiglet import Figlet
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel

from data import ANALYSIS_LABELS, LANGUAGE_CODES, OutputSchema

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


def print_calibration_help(console: Console) -> None:
    console.print(
        "[bold magenta]calibration levels:[/]\n"
        "[bold cyan]1 (minimal)[/]: barely present, near-zero trace\n"
        "[bold green]2 (low)[/]: subtle, restrained, understated presence\n"
        "[bold yellow]3 (moderate)[/]: balanced, natural baseline level\n"
        "[bold dark_orange]4 (high)[/]: strong, prominent, dominant trait\n"
        "[bold red]5 (extreme)[/]: absolute maximum, peak intensity"
    )


def print_token(console: Console, token: str) -> None:
    console.print(f"[bold green]your token is:[/] {token}")


def print_invalid_token(console: Console) -> None:
    console.print(
        "[bold red]invalid token. expected: "
        f"NAVI-({'/'.join(LANGUAGE_CODES)})-XXXX-XXXX-XXXX "
        "(digits 1–5)[/]"
    )


def copy_to_clipboard(console: Console, text: str, label: str) -> None:
    pyperclip.copy(text)
    console.print(f"[bold green]{label} copied to clipboard![/]")


def print_analysis(console: Console, result: OutputSchema, language: str) -> None:
    vibe_label, strength_label, weakness_label = ANALYSIS_LABELS[language]
    result_text = (
        f"\n• [bold green]{vibe_label}:[/] {escape(result.vibe)}"
        f"\n• [bold green]{strength_label}:[/] {escape(result.strength)}"
        f"\n• [bold green]{weakness_label}:[/] {escape(result.weakness)}\n"
    )
    analysis_panel = Panel(
        result_text, title=escape(result.archetype), border_style="bold green"
    )
    console.print(analysis_panel)
