"""Talk to a local Ollama server using only the Python standard library."""
import json
import urllib.error
import urllib.request

OLLAMA = "http://localhost:11434"
CHAT_MODEL = "gemma2:2b"
EMBED_MODEL = "nomic-embed-text"


def _post(path, body):
    request = urllib.request.Request(OLLAMA + path, json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=600) as response:
            return json.load(response)
    except urllib.error.URLError as error:
        raise RuntimeError(f"Ollama request failed ({error}). Is Ollama running and the model pulled?") from error


def chat(messages, max_tokens, temperature=0.0):
    body = {"model": CHAT_MODEL, "messages": messages, "stream": False,
            "options": {"num_predict": max_tokens, "temperature": temperature}}
    return _post("/api/chat", body)["message"]["content"].strip()


def embed(text):
    return _post("/api/embed", {"model": EMBED_MODEL, "input": text})["embeddings"][0]
