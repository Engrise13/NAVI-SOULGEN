from rich.console import Console

import logic
import output

console = Console()


def main() -> None:
    output.print_banner(console)
    actions = {
        "calibrate": logic.handle_calibrate,
        "inspect": logic.handle_inspect,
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
