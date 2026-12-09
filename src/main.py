import random

import pyperclip
from rich.console import Console
from rich.prompt import Confirm, Prompt

from logic import analyze, generate, parse_token
from model_data import RULES_BY_LANGUAGE
from output import print_analysis, print_banner

LANGUAGE_CODES = [language.upper() for language in RULES_BY_LANGUAGE]
TRAIT_LEVELS = ["1", "2", "3", "4", "5"]

TRAIT_DESCRIPTIONS = {
    "warmth": "empathy and emotional involvement",
    "sharpness": "degree of sarcasm and irony",
    "chaos": "non-linear thinking and associative leaps",
    "ego": "level of confidence and conversational dominance",
    "verbosity": "text length and depth of detail",
    "formality": "speech register from slang to legalese",
    "expressiveness": "emotional intensity and tonal vividness",
    "pedantry": "precision of terms and attention to detail",
    "proactivity": "initiative and tendency to ask follow-ups",
    "caution": "focus on risks, pitfalls, and safety",
    "metaphor": "use of analogies, imagery, and allegories",
    "skepticism": "critical scrutiny of premises and contradictions",
}

CALIBRATION_HELP = (
    "[bold magenta]calibration levels:[/]\n"
    "[bold cyan]1 (minimal)[/]: barely present, near-zero trace\n"
    "[bold green]2 (low)[/]: subtle, restrained, understated presence\n"
    "[bold yellow]3 (moderate)[/]: balanced, natural baseline level\n"
    "[bold dark_orange]4 (high)[/]: strong, prominent, dominant trait\n"
    "[bold red]5 (extreme)[/]: absolute maximum, peak intensity"
)

console = Console()


def copy_to_clipboard(text: str, label: str) -> None:
    pyperclip.copy(text)
    console.print(f"[bold green]{label} copied to clipboard![/]")


def handle_inspect() -> None:
    token = Prompt.ask("[bold green]enter token[/]", console=console)
    profile = parse_token(token)
    if profile is None:
        console.print(
            "[bold red]invalid token. expected: "
            f"NAVI-({'/'.join(LANGUAGE_CODES)})-XXXX-XXXX-XXXX "
            "(digits 1–5)[/]"
        )
        return

    language, soul, speech, mind = profile
    prompt_text = generate(soul, speech, mind, language)

    choice = Prompt.ask(
        "[bold green]select an option[/]",
        console=console,
        choices=["analyze", "prompt"],
        default="analyze",
    )

    if choice == "prompt":
        copy_to_clipboard(prompt_text, "prompt")
        return

    model_name = Prompt.ask(
        "[bold green]model[/]", console=console, default="qwen3.5:4b"
    )
    with console.status("[bold green]analyzing personality...[/]", spinner="aesthetic"):
        result = analyze(
            model_name=model_name,
            language=language,
            prompt_text=prompt_text,
        )
    print_analysis(console, result, language)

    if Confirm.ask("[bold green]copy prompt to clipboard[/]", console=console):
        copy_to_clipboard(prompt_text, "prompt")


def handle_calibrate() -> None:
    language_code = Prompt.ask(
        "[bold green]language[/]", console=console, choices=LANGUAGE_CODES, default="EN"
    )
    language = language_code.lower()
    is_random = Confirm.ask(
        "[bold green]random token generation[/]", console=console, default=False
    )
    if not is_random:
        console.print(CALIBRATION_HELP)

    groups = []
    for group_rules in RULES_BY_LANGUAGE[language]:
        if is_random:
            levels = random.choices(TRAIT_LEVELS, k=len(group_rules))
        else:
            levels = []
            for trait in group_rules:
                description = TRAIT_DESCRIPTIONS[trait]
                level = Prompt.ask(
                    f"[bold green]{trait} ({description})[/]",
                    console=console,
                    choices=TRAIT_LEVELS,
                    default="3",
                )
                levels.append(level)
        groups.append("".join(levels))

    soul, speech, mind = groups
    token = f"NAVI-{language_code}-{soul}-{speech}-{mind}"

    console.print(f"[bold green]your token is:[/] {token}")
    clipboard_choice = Prompt.ask(
        "[bold green]copy to clipboard[/]",
        console=console,
        choices=["prompt", "token", "none"],
        default="prompt",
    )
    if clipboard_choice == "prompt":
        prompt_text = generate(soul, speech, mind, language)
        copy_to_clipboard(prompt_text, "prompt")
    elif clipboard_choice == "token":
        copy_to_clipboard(token, "token")


def main() -> None:
    print_banner(console)
    actions = {
        "calibrate": handle_calibrate,
        "inspect": handle_inspect,
    }

    while True:
        action = Prompt.ask(
            "[bold green]choose action[/]",
            console=console,
            choices=[*actions, "quit"],
            default="calibrate",
        )
        if action == "quit":
            console.print("[red]quit![/]")
            return

        try:
            actions[action]()
        except EOFError:
            raise
        except Exception as error:  # noqa: BLE001
            console.print(str(error), style="red", markup=False, highlight=False)


if __name__ == "__main__":
    try:
        main()
    except EOFError:
        pass
    except KeyboardInterrupt:
        console.print("\n[bold red]quit![/]")
