import pyperclip
from pyfiglet import Figlet
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text

import data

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
    console.print(
        Panel(start_text, title=f"{APP_NAME} v1.0", border_style="bold green")
    )


def print_calibration_help(console: Console) -> None:
    console.print(
        "[bold magenta]calibration levels:[/]\n"
        "[bold cyan]1 (minimal)[/]: barely present, near-zero trace\n"
        "[bold green]2 (low)[/]: subtle, restrained, understated presence\n"
        "[bold yellow]3 (moderate)[/]: balanced, natural baseline level\n"
        "[bold dark_orange]4 (high)[/]: strong, prominent, dominant trait\n"
        "[bold red]5 (extreme)[/]: absolute maximum, peak intensity"
    )


def ask_choice(console: Console, label: str, choices: list[str], default: str) -> str:
    return Prompt.ask(
        f"[bold green]{label}[/]", console=console, choices=choices, default=default
    )


def ask_groups(console: Console, language: str) -> list[str]:
    print_calibration_help(console)
    groups = []
    for rules in data.RULES_BY_LANGUAGE[language]:
        levels = []
        for trait in rules:
            description = data.TRAIT_DESCRIPTIONS[trait]
            level = ask_choice(
                console, f"{trait} ({description})", data.TRAIT_LEVELS, "3"
            )
            levels.append(level)
        groups.append("".join(levels))
    return groups


def print_token(console: Console, token: str) -> None:
    console.print(f"[bold green]your token is:[/] {token}")


def print_invalid_token(console: Console) -> None:
    console.print(
        "[bold red]invalid token. expected: "
        f"NAVI-({'/'.join(data.LANGUAGE_CODES)})-XXXX-XXXX-XXXX "
        "(digits 1–5)[/]"
    )


def copy_to_clipboard(console: Console, text: str, label: str) -> None:
    try:
        pyperclip.copy(text)
        # some clipboard backends ignore failures from the copy command
        copied = pyperclip.paste() == text
    except Exception:  # noqa: BLE001
        copied = False

    if copied:
        console.print(f"[bold green]{label} copied to clipboard![/]")
        return

    console.print(f"could not copy {label} to clipboard", style="red")
    if label == "prompt":
        console.print(Text(text), soft_wrap=True)


def print_analysis(console: Console, result: data.OutputSchema, language: str) -> None:
    values = (result.vibe, result.strength, result.weakness)
    lines = []
    for label, value in zip(data.ANALYSIS_LABELS[language], values, strict=True):
        lines.append(f"• [bold green]{label}:[/] {escape(value)}")

    result_text = "\n".join(lines)
    console.print(
        Panel(
            f"\n{result_text}\n",
            title=escape(result.archetype),
            border_style="bold green",
        )
    )
