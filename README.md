# NAVI SOULGEN

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="python" />
  <img src="https://img.shields.io/badge/Ollama-Local_LLM-000000?style=flat-square&logo=ollama&logoColor=white" alt="ollama" />
  <img src="https://img.shields.io/badge/Pydantic-v2-E92063?style=flat-square&logo=pydantic&logoColor=white" alt="pydantic" />
  <img src="https://img.shields.io/badge/Rich-CLI-00D26A?style=flat-square" alt="rich" />
  <img src="https://img.shields.io/badge/PyFiglet-ASCII-FF6F00?style=flat-square" alt="pyfiglet" />
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="license" />
</p>

a terminal tool that turns 12 personality traits into an english or russian system prompt. share a profile as a token like `NAVI-EN-3333-3333-3333` and use it to reconstruct the same prompt.

![navi soulgen terminal interface](showcase.png)

## quick start

requires python 3.10+.

```bash
python -m pip install -r requirements.txt
python src/main.py
```

choose `calibrate` to set the traits manually or generate a random profile. choose `inspect` and paste a token to reconstruct its prompt or analyze the profile.

for persona analysis, install and start [ollama](https://ollama.com/) and download the default model with `ollama pull qwen3.5:4b`.

## behavior

- creates tokens and reconstructs prompts without a running ollama server.
- copies the prompt or token to the clipboard from `calibrate`. `inspect` can copy the reconstructed prompt.
- validates the analysis with pydantic and displays the archetype, vibe, strength, and weakness with rich.

[mit license](LICENSE)
