import random
import re

import pyperclip
from rich.console import Console
from rich.prompt import Confirm, Prompt

from logic import RULES_MAP, analyze, generate
from output import print_analysis, print_banner

console = Console()

TOKEN_PATTERN = re.compile(r"NAVI-(EN|RU)-([1-5]{4})-([1-5]{4})-([1-5]{4})")
LEVELS = ["1", "2", "3", "4", "5"]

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


def copy_to_clipboard(text: str, what: str) -> None:
    pyperclip.copy(text)
    console.print(f"[bold green]{what} copied to clipboard![/]")


def handle_inspect() -> None:
    token = Prompt.ask("[bold green]enter token[/]").strip().upper()
    match = TOKEN_PATTERN.fullmatch(token)
    if not match:
        console.print(
            "[bold red]invalid token. expected: NAVI-(EN/RU)-XXXX-XXXX-XXXX "
            "(digits 1–5)[/]"
        )
        return

    language, soul, speech, mind = match.groups()
    lang = language.lower()
    prompt = generate(soul, speech, mind, lang)

    choice = Prompt.ask(
        "[bold green]select an option[/]",
        choices=["analyze", "prompt"],
        default="analyze",
    )

    if choice == "prompt":
        copy_to_clipboard(prompt, "prompt")
        return

    model = Prompt.ask("[bold green]model[/]", default="qwen3.5:4b")
    with console.status("[bold green]analyzing personality...[/]", spinner="aesthetic"):
        result = analyze(model, lang, prompt)
    print_analysis(console, result, lang)

    if Confirm.ask("[bold green]copy prompt to clipboard[/]"):
        copy_to_clipboard(prompt, "prompt")


def handle_calibrate() -> None:
    language = Prompt.ask("[bold green]language[/]", choices=["EN", "RU"], default="EN")
    lang = language.lower()
    is_random = Confirm.ask("[bold green]random token generation[/]", default=False)
    if not is_random:
        console.print(CALIBRATION_HELP)

    groups = []
    for rules in RULES_MAP[lang]:
        if is_random:
            levels = random.choices(LEVELS, k=len(rules))
        else:
            levels = []
            for trait in rules:
                description = TRAIT_DESCRIPTIONS[trait]
                level = Prompt.ask(
                    f"[bold green]{trait} ({description})[/]",
                    choices=LEVELS,
                    default="3",
                )
                levels.append(level)
        groups.append("".join(levels))

    soul, speech, mind = groups
    token = f"NAVI-{language}-{soul}-{speech}-{mind}"

    console.print(f"[bold green]your token is:[/] {token}")
    clipboard = Prompt.ask(
        "[bold green]copy to clipboard[/]",
        choices=["prompt", "token", "none"],
        default="prompt",
    )
    if clipboard == "prompt":
        prompt = generate(soul, speech, mind, lang)
        copy_to_clipboard(prompt, "prompt")
    elif clipboard == "token":
        copy_to_clipboard(token, "token")


def main() -> None:
    print_banner(console)
    actions = {
        "calibrate": handle_calibrate,
        "inspect": handle_inspect,
    }

    while True:
        try:
            action = Prompt.ask(
                "[bold green]choose action[/]",
                choices=[*actions, "quit"],
                default="calibrate",
            )
            if action == "quit":
                console.print("[red]quit![/]")
                break
            actions[action]()

        except EOFError:
            break
        except KeyboardInterrupt:
            console.print("\n[bold red]quit![/]")
            break
        except Exception as error:  # noqa: BLE001
            console.print(str(error), style="red", markup=False, highlight=False)


if __name__ == "__main__":
    main()
