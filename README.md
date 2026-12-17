# navi soulgen

<p align="left">
  <img src="https://img.shields.io/badge/python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="python" />
  <img src="https://img.shields.io/badge/ollama-local_LLM-000000?style=flat-square&logo=ollama&logoColor=white" alt="ollama" />
  <img src="https://img.shields.io/badge/pydantic-v2-E92063?style=flat-square&logo=pydantic&logoColor=white" alt="pydantic" />
  <img src="https://img.shields.io/badge/rich-CLI-00D26A?style=flat-square" alt="rich" />
  <img src="https://img.shields.io/badge/pyfiglet-ASCII-FF6F00?style=flat-square" alt="pyfiglet" />
  <img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" alt="license" />
</p>

a terminal tool that turns 12 personality traits into an english or russian system prompt. share a profile as a token like `NAVI-EN-3333-3333-3333` and use it to reconstruct the same prompt.

![navi soulgen terminal interface](showcase.png)

## motivation

navi soulgen combines adjustable personality traits into distinct system prompts for AI personas.

a compact token stores the language and trait levels. anyone with the token can decode it locally to reconstruct the same prompt.

## quick start

requires python 3.10+.

```bash
python -m pip install -r requirements.txt
python src/main.py
```

- `calibrate` sets the traits manually or generates a random profile. choose whether to copy the token or its prompt.
- `inspect` accepts an existing token. choose `prompt` to get the reconstructed prompt or `analyze` to view the persona analysis.

try a profile from [`sample_tokens.md`](sample_tokens.md) with `inspect`.

for `analyze`, start [ollama](https://ollama.com/) and pull the default model with `ollama pull qwen3.5:4b`.

## behavior

- tokens use `EN` or `RU` and three groups of four trait levels, each from `1` to `5`.
- token generation and prompt reconstruction run without ollama.
- if copying a prompt to the clipboard fails, the app prints it in the terminal.
- persona analysis uses ollama's JSON mode with `temperature=0.2`. pydantic validates the response, and rich displays the archetype, vibe, strength, and weakness.

## structure

- [`main.py`](src/main.py) routes the menu choices for `calibrate` and `inspect`.
- [`logic.py`](src/logic.py) builds and parses tokens, reconstructs prompts and requests persona analysis.
- [`data.py`](src/data.py) defines the traits, language rules, request temperature, model prompts and response schema. the trait order in each rule group determines the digit positions in existing tokens.
- [`output.py`](src/output.py) prompts for trait levels, renders results and handles clipboard output.

[MIT license](LICENSE)
