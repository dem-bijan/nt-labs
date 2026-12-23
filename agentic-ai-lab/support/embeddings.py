"""Local embeddings through Ollama's /api/embed endpoint (model all-minilm)."""

import os

import requests

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "all-minilm")


def embed(text: str, timeout: float = 30) -> list[float]:
    response = requests.post(
        f"{OLLAMA_URL}/api/embed", json={"model": EMBED_MODEL, "input": text}, timeout=timeout
    )
    response.raise_for_status()
    return response.json()["embeddings"][0]  # first vector of the batch
