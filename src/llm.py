import os
import json
import requests
from typing import Optional

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:0.6b")

def generate(prompt: str, system: Optional[str] = None) -> str:
    payload = {"model": OLLAMA_MODEL, "prompt": prompt, "stream": False}
    if system:
        payload["system"] = system
    resp = requests.post(f"{OLLAMA_HOST}/api/generate", json=payload, timeout=60)
    resp.raise_for_status()
    return resp.json()["response"]

def generate_stream(prompt: str, system: Optional[str] = None):
    payload = {"model": OLLAMA_MODEL, "prompt": prompt, "stream": True}
    if system:
        payload["system"] = system
    resp = requests.post(f"{OLLAMA_HOST}/api/generate", json=payload, stream=True, timeout=60)
    resp.raise_for_status()
    for line in resp.iter_lines():
        if line:
            chunk = json.loads(line)
            if chunk.get("response"):
                yield chunk["response"]
