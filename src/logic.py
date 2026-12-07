from collections.abc import Sequence

import ollama
from pydantic import ValidationError

from model_data import (
    ANALYZE_PROMPT,
    MIND_RULES_EN,
    MIND_RULES_RU,
    SOUL_RULES_EN,
    SOUL_RULES_RU,
    SPEECH_RULES_EN,
    SPEECH_RULES_RU,
    AnalysisResult,
)

RULES_MAP = {
    "ru": (SOUL_RULES_RU, SPEECH_RULES_RU, MIND_RULES_RU),
    "en": (SOUL_RULES_EN, SPEECH_RULES_EN, MIND_RULES_EN),
}


def generate(
    soul: Sequence[str],
    speech: Sequence[str],
    mind: Sequence[str],  #  sequence is something with indexes
    lang: str,
) -> str:
    if lang not in RULES_MAP:
        raise ValueError(f"unsupported language: {lang}")

    instructions = []
    # pair each groups rules with its levels, like "SOUL_RULES_RU" and "2345"
    for group_rules, selected_levels in zip(
        RULES_MAP[lang], (soul, speech, mind), strict=True
    ):
        # pair each traits phrase dictionary with one level
        for phrases_by_level, selected_level in zip(
            group_rules.values(), selected_levels, strict=True
        ):
            # use the level as the key to get one phrase
            instructions.append(phrases_by_level[selected_level])
    return "\n".join(instructions)


def analyze(model: str, lang: str, user_prompt: str) -> AnalysisResult:
    if lang not in ANALYZE_PROMPT:
        raise ValueError(f"unsupported language: {lang}")

    try:
        response = ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": ANALYZE_PROMPT[lang]},
                {"role": "user", "content": user_prompt},
            ],
            think=False,
            format="json",
        )
    except ollama.ResponseError as err:
        raise RuntimeError(f"ollama error ({model}): {err.error}") from err

    content = response.message.content
    if content is None:
        content = ""

    try:
        return AnalysisResult.model_validate_json(content)
    except ValidationError as err:
        raise ValueError(f"{model}: invalid analysis response") from err
