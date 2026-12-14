import random
import re
from collections.abc import Sequence

import ollama
from pydantic import ValidationError
from rich.console import Console
from rich.prompt import Confirm, Prompt

import output
from data import (
    ANALYSIS_TEMPERATURE,
    DEFAULT_MODEL,
    LANGUAGE_CODES,
    RULES_BY_LANGUAGE,
    SYSTEM_PROMPTS_BY_LANGUAGE,
    TRAIT_LEVELS,
    OutputSchema,
)

TOKEN_PATTERN = re.compile(r"NAVI-([A-Z]{2})-([1-5]{4})-([1-5]{4})-([1-5]{4})")


def random_groups(language: str) -> list[str]:
    groups = []
    for group_rules in RULES_BY_LANGUAGE[language]:
        levels = random.choices(TRAIT_LEVELS, k=len(group_rules))
        groups.append("".join(levels))
    return groups


def make_token(language: str, groups: list[str]) -> str:
    return "-".join(("NAVI", language.upper(), *groups))


def parse_token(token: str) -> tuple[str, str, str, str] | None:
    match = TOKEN_PATTERN.fullmatch(token.strip().upper())
    if match is None:
        return None

    language_code, soul, speech, mind = match.groups()
    language = language_code.lower()
    if language not in RULES_BY_LANGUAGE:
        return None

    return language, soul, speech, mind


def generate(
    soul: Sequence[str],
    speech: Sequence[str],
    mind: Sequence[str],
    language: str,
) -> str:
    rule_groups = RULES_BY_LANGUAGE.get(language)
    if rule_groups is None:
        raise ValueError(f"unsupported language: {language}")

    token_groups = (soul, speech, mind)
    instructions = []
    # digit positions follow the order of traits in each rule dictionary
    for rules, levels in zip(rule_groups, token_groups, strict=True):
        for phrases, level in zip(rules.values(), levels, strict=True):
            instructions.append(phrases[level])
    return "\n".join(instructions)


def analyze(model_name: str, language: str, prompt_text: str) -> OutputSchema:
    system_prompt = SYSTEM_PROMPTS_BY_LANGUAGE.get(language)
    if system_prompt is None:
        raise ValueError(f"unsupported language: {language}")

    model_name = model_name.strip()
    if not model_name:
        raise ValueError("model name cannot be empty")

    try:
        response = ollama.chat(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt_text},
            ],
            think=False,
            format="json",
            options={"temperature": ANALYSIS_TEMPERATURE},
        )
    except ollama.ResponseError as exc:
        raise RuntimeError(f"ollama error ({model_name}): {exc.error}") from exc

    content = response.message.content
    if not content or not content.strip():
        raise ValueError("model returned an empty response")

    try:
        return OutputSchema.model_validate_json(content)
    except ValidationError as exc:
        raise ValueError("model response failed schema validation") from exc


def handle_inspect(console: Console) -> None:
    token = Prompt.ask("[bold green]enter token[/]", console=console)
    profile = parse_token(token)
    if profile is None:
        output.print_invalid_token(console)
        return

    language, *groups = profile
    prompt_text = generate(*groups, language=language)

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
            result = analyze(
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
        groups = random_groups(language)
    else:
        groups = output.ask_groups(console, language)

    token = make_token(language, groups)
    output.print_token(console, token)
    clipboard_choice = output.ask_choice(
        console, "copy to clipboard", ["prompt", "token", "none"], "prompt"
    )
    if clipboard_choice == "prompt":
        prompt_text = generate(*groups, language=language)
        output.copy_to_clipboard(console, prompt_text, "prompt")
    elif clipboard_choice == "token":
        output.copy_to_clipboard(console, token, "token")
