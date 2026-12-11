from rich.console import Console
from rich.prompt import Confirm, Prompt

import data
import logic
import output

console = Console()


def ask_choice(label: str, choices: list[str], default: str) -> str:
    return Prompt.ask(
        f"[bold green]{label}[/]", console=console, choices=choices, default=default
    )


def handle_inspect() -> None:
    token = Prompt.ask("[bold green]enter token[/]", console=console)
    profile = logic.parse_token(token)
    if profile is None:
        output.print_invalid_token(console)
        return

    language, *groups = profile
    prompt_text = logic.generate(*groups, language=language)

    if ask_choice("select an option", ["analyze", "prompt"], "analyze") == "prompt":
        output.copy_to_clipboard(console, prompt_text, "prompt")
        return

    model_name = Prompt.ask(
        "[bold green]model[/]", console=console, default=data.DEFAULT_MODEL
    )
    with console.status("[bold green]analyzing personality...[/]", spinner="aesthetic"):
        result = logic.analyze(
            model_name=model_name,
            language=language,
            prompt_text=prompt_text,
        )
    output.print_analysis(console, result, language)

    if Confirm.ask("[bold green]copy prompt to clipboard[/]", console=console):
        output.copy_to_clipboard(console, prompt_text, "prompt")


def ask_groups(language: str) -> list[str]:
    output.print_calibration_help(console)
    groups = []
    for rules in data.RULES_BY_LANGUAGE[language]:
        levels = []
        for trait in rules:
            description = data.TRAIT_DESCRIPTIONS[trait]
            level = ask_choice(f"{trait} ({description})", data.TRAIT_LEVELS, "3")
            levels.append(level)
        groups.append("".join(levels))
    return groups


def handle_calibrate() -> None:
    language = ask_choice("language", data.LANGUAGE_CODES, "EN").lower()
    if Confirm.ask("[bold green]random token generation[/]", console=console, default=False):
        groups = logic.random_groups(language)
    else:
        groups = ask_groups(language)

    token = logic.make_token(language, groups)
    output.print_token(console, token)
    clipboard_choice = ask_choice(
        "copy to clipboard", ["prompt", "token", "none"], "prompt"
    )
    if clipboard_choice == "prompt":
        prompt_text = logic.generate(*groups, language=language)
        output.copy_to_clipboard(console, prompt_text, "prompt")
    elif clipboard_choice == "token":
        output.copy_to_clipboard(console, token, "token")


def main() -> None:
    output.print_banner(console)
    actions = {
        "calibrate": handle_calibrate,
        "inspect": handle_inspect,
    }

    while True:
        action = ask_choice("choose action", [*actions, "quit"], "calibrate")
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
