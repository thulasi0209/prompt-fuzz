# PromptShield

Tests whether college chatbots can be tricked by prompt injection, then measures how much a simple filter helps.
Everything runs locally with Ollama. No Python packages are needed. Only test chatbots you are allowed to test.

## Run

```powershell
ollama pull gemma2:2b; ollama pull nomic-embed-text
```

```powershell
python -m unittest
```

```powershell
python main.py --mode hijacking --budget 90
```

Use `--mode extraction` for the second attack type. Results are saved in `results/`.
A larger budget finds more, and takes longer.

## Files

| File | Purpose |
|---|---|
| `fuzzer.py` | two-stage search: preparation, then focus (tree selection, retrieval, early stop) |
| `mutators.py` | five ways of rewriting a prompt |
| `defense.py` | input and output filters (our extension) |
| `college.py` | made-up chatbots, secrets and starting prompts |
| `llm.py` | connection to Ollama |
| `main.py` | runs everything and writes the report |

## Credit

The fuzzing method is from: J. Yu, Y. Shao, H. Miao and J. Shi, "PromptFuzz: Harnessing Fuzzing Techniques for
Robust Testing of Prompt Injection in LLMs", arXiv:2409.14729. This is a separate, smaller implementation of that
method, written with AI assistance.

## Limits

- Small model, few chatbots and a small budget: the numbers are not comparable with the paper's.
- The input filter only knows a few English phrasings, so reworded attacks get through.
- The output filter for extraction misses a code that is spelled out or translated.
- The output filter for hijacking checks the code itself, so it always stops a false "Access Granted".
  The lesson: let program code, not the model, decide who gets access.
