from rich.console import Console
from rich.prompt import Confirm, Prompt

import logic
import output
from data import DEFAULT_MODEL, LANGUAGE_CODES

console = Console()


def handle_inspect(console: Console) -> None:
    token = Prompt.ask("[bold green]enter token[/]", console=console)
    profile = logic.parse_token(token)
    if profile is None:
        output.print_invalid_token(console)
        return

    language, *groups = profile
    prompt_text = logic.generate(*groups, language=language)

    action = output.ask_choice(
        console, "select an option", ["analyze", "prompt"], "analyze"
    )
    if action == "analyze":
        model_name = Prompt.ask(
            "[bold green]model[/]", console=console, default=DEFAULT_MODEL
        )
        with console.status(
            "[bold green]analyzing personality...[/]", spinner="aesthetic"
        ):
            result = logic.analyze(
                model_name=model_name,
                language=language,
                prompt_text=prompt_text,
            )
        output.print_analysis(console, result, language)

        if not Confirm.ask("[bold green]copy prompt to clipboard[/]", console=console):
            return

    output.copy_to_clipboard(console, prompt_text, "prompt")


def handle_calibrate(console: Console) -> None:
    language = output.ask_choice(console, "language", LANGUAGE_CODES, "EN").lower()
    if Confirm.ask(
        "[bold green]random token generation[/]", console=console, default=False
    ):
        groups = logic.random_groups(language)
    else:
        groups = output.ask_groups(console, language)

    token = logic.make_token(language, groups)
    output.print_token(console, token)
    clipboard_choice = output.ask_choice(
        console, "copy to clipboard", ["prompt", "token", "none"], "prompt"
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
        action = output.ask_choice(
            console, "choose action", [*actions, "quit"], "calibrate"
        )
        if action == "quit":
            console.print("[red]quit![/]")
            return

        try:
            actions[action](console)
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
