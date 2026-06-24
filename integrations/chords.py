import os
import httpx
from integrations.chords_sources import fetch_cifraclub

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")


def _ollama_fallback(song: str, instrument: str) -> str:
    prompt = (
        f"Me dê a cifra completa de '{song}' para {instrument}. "
        "Inclua acordes, progressão harmônica e letra se possível. "
        "Seja conciso e preciso."
    )
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }
    try:
        r = httpx.post(OLLAMA_URL, json=payload, timeout=30)
        r.raise_for_status()
        return r.json()["message"]["content"]
    except Exception as e:
        return f"Não consegui buscar a cifra de '{song}'. ({e})"


def get_chords(song: str, instrument: str = "violão") -> str:
    result = fetch_cifraclub(song, instrument)
    if result:
        return result
    return _ollama_fallback(song, instrument)
