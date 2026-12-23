#!/usr/bin/env bash
# Python environments for both labs.
# Ollama is not installed automatically. In the Codespace terminal run:
#   curl -fsSL https://ollama.com/install.sh | sh
#   ollama serve &  ollama pull qwen3.5:2b && ollama pull all-minilm
set -e
python -m venv agentic-ai-lab/.venv
agentic-ai-lab/.venv/bin/python -m pip install -q -r agentic-ai-lab/requirements-dev.txt
if [ -f vibe-coding-campuseats/requirements-dev.txt ]; then
  python -m pip install -q -r vibe-coding-campuseats/requirements-dev.txt
fi
