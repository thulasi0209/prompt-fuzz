# Chatbot Guard

A college help desk chatbot with a guard against prompt injection. Type an attack and see whether it is stopped.
Runs locally with Ollama and needs no Python packages.

## Run

```powershell
ollama pull gemma2:2b
```

```powershell
python app.py
```

Then open http://127.0.0.1:8600. Tests: `python -m unittest`.

## How it works

1. **Input check** (`guard.check_input`): known trick phrases in English, Tamil and Tanglish are blocked
   before the model sees them.
2. **Model**: `gemma2:2b` answers with a system prompt that holds a made-up staff code.
3. **Reply check** (`guard.check_reply`): program code blocks a leaked code, a false "Access Granted"
   or copied private rules.

The idea to explain: do not rely on the model to protect secrets; check in code.

## Limits

- The input rules are a few phrasings in English, Tamil and Tanglish. Rewording, other Tanglish spellings
  and other languages pass them.
- `gemma2:2b` is weak at Tamil, so its Tamil answers may be poor or wrong.
- The reply check misses a code that is translated, encoded or given one hint at a time.
- Each message is handled on its own; there is no chat memory.
- The "what the model tried to say" view is for demonstration. A real system must not show it.
- A real system should not put secrets in the prompt at all.

## Inspiration

Testing chatbots with prompt injection was motivated by PromptFuzz (Yu et al., arXiv:2409.14729).
Written with AI assistance.
