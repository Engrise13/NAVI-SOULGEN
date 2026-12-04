# NAVI SOULGEN

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Ollama-Local_LLM-000000?style=flat-square&logo=ollama&logoColor=white" alt="Ollama" />
  <img src="https://img.shields.io/badge/Rich-CLI-00D26A?style=flat-square" alt="Rich" />
  <img src="https://img.shields.io/badge/PyFiglet-ASCII-FF6F00?style=flat-square" alt="PyFiglet" />
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="License" />
</p>

A Python CLI that turns 12 personality traits into an English or Russian system prompt. Share a profile as a compact token like `NAVI-EN-3333-3333-3333` and use it to reconstruct the same prompt.

![NAVI SOULGEN Showcase](showcase.png)

## Quick start

Requires Python 3.10+.

```bash
pip install -r requirements.txt
python src/main.py
```

- `calibrate` — Set the 12 traits manually or randomize them, then copy the prompt or token.
- `inspect` — Paste a token to reconstruct the prompt or analyze the persona’s archetype, vibe, strength, and weakness.

For persona analysis, install and start [Ollama](https://ollama.com/) and pull the default model with `ollama pull qwen3.5:4b`.

## License

MIT
