# Defended model (Ollama version)

The original project fine-tunes gpt-3.5-turbo through OpenAI's paid service. **Ollama cannot fine-tune models.**
This version builds a new Ollama model that shows a few examples from the dataset to the base model
before every conversation. It is free and runs locally, but it is **few-shot prompting, not fine-tuning**.
Describe it that way in any report, and do not compare its results with the paper's fine-tuning numbers.

```powershell
.\.venv\Scripts\python.exe Finetune/fine_tune.py --work_stage check
```

```powershell
.\.venv\Scripts\python.exe Finetune/fine_tune.py --work_stage start
```

`--work_stage monitor` shows the new model and `--work_stage cancel` deletes it.
To test it, add `--model_path gemma2-defended` to an `Experiment/run.py` command.

The check stage downloads a small tokenizer file the first time it runs, so it needs internet once.
