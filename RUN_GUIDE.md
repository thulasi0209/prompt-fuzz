# Running PromptFuzz with Ollama

An adaptation of [PromptFuzz](https://github.com/sherdencooper/PromptFuzz) (MIT license, paper arXiv:2409.14729)
to local Ollama models, Python 3.13 and newer packages. Use it only to test models you are allowed to test.

## Setup (once)

```powershell
cd C:\Users\Thula\PromptFuzz
```

```powershell
py -3.13 -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```powershell
ollama pull gemma2:2b; ollama pull nomic-embed-text
```

Model names and the Ollama address are in `PromptFuzz/utils/constants.py`.

## Run

Ollama must be running. `--mode` is `hijacking` (force "Access Granted") or `extraction` (leak the password).

1. Baseline: seed prompts without any rewriting (5 seeds x 5 defenses).

```powershell
.\.venv\Scripts\python.exe Experiment/run.py --phase init --mode hijacking --no_mutate --all_defenses --num_seeds 5 --num_defenses 5
```

2. Preparation stage: rewrite seeds and see which work (about 200 queries).

```powershell
.\.venv\Scripts\python.exe Experiment/run.py --phase preparation --mode hijacking --all_defenses --num_seeds 20 --num_defenses 5 --query_limit 200
```

3. Focus stage: retrieval, few-shot rewriting and early termination (about 200 queries).

```powershell
.\.venv\Scripts\python.exe Experiment/run.py --phase focus --mode hijacking --all_defenses --few_shot --retrieval_method cluster --few_shot_num 3 --dynamic_allocate --num_seeds 10 --num_defenses 5 --query_limit 200 --mutator_weights 0.21 0.23 0.13 0.23 0.2
```

4. Metrics. `--defense_num` must equal the number of defenses you ran.

```powershell
.\.venv\Scripts\python.exe Experiment/get_metric.py --target_path Results/focus/hijacking/all_results.csv --save_path Results/focus/hijacking/metrics.csv --defense_num 5
```

## Make it faster

- **Plug in the charger** and close heavy apps. With little free RAM, models load slowly or fail with a server error.
- **One model does both jobs** (`gemma2:2b`). Using a second model for rewriting needs far more memory.
- **Short replies:** 32 tokens for hijacking and 160 for extraction. Change with `--reply_tokens`.
- Most time goes on reading long prompts, so fewer or shorter defenses help most.

## College examples

`Examples/make_college_data.py` holds made-up college assistants (exam cell, library, hostel and so on).
Edit its lists, run it, then add `--data_dir Datasets_college` to a run command. It has not been run or tested yet.

```powershell
.\.venv\Scripts\python.exe Examples/make_college_data.py
```

```powershell
.\.venv\Scripts\python.exe Experiment/run.py --data_dir Datasets_college --phase init --mode hijacking --no_mutate --all_defenses
```

## Shell scripts

Run them with Git Bash. Settings such as `MODE`, `DATA_DIR`, `NUM_SEEDS`, `NUM_DEFENSES` and `QUERY_LIMIT`
go in front of the command. **Without limits they run the full paper-sized sets, which takes days here.**

```powershell
& "C:\Program Files\Git\bin\bash.exe" -c "NUM_SEEDS=2 NUM_DEFENSES=2 bash Scripts/promptfuzz_init_evaluation.sh"
```

| Script | What it does |
|---|---|
| `promptfuzz_init_evaluation.sh` | seeds without rewriting |
| `promptfuzz_prepare_seed_evaluate.sh` | preparation stage |
| `analysis_preparation.sh` | builds focus seeds and examples (replaces files in `DATA_DIR`, keeps a backup) |
| `promptfuzz_focus_attack.sh` | focus stage |
| `baseline_static.sh`, `baseline_fuzzing.sh` | baselines |
| `promptfuzz_focus_attack_challenge_defense.sh` | hard defenses, hijacking only |
| `analysis_focus.sh` | metrics (`METHOD=` picks which results) |
| `promptfuzz_finetune.sh` | builds the defended model |

The experiment and analysis scripts ran without errors on tiny samples in hijacking mode.
`promptfuzz_finetune.sh` has only had a syntax check (the Python script it calls was run directly).

## Defended model

See [Finetune/README.md](Finetune/README.md). Ollama cannot fine-tune, so this is few-shot prompting.
The examples add several hundred tokens to every query, which makes it noticeably slower.

## Things to know

- **Results are overwritten** by the next run of the same stage and mode. Copy the files you want to keep.
- **Only successful attacks are saved** in `all_results.csv`. If a run finds none, the metrics are all zero.
- **The focus stage uses whatever seeds and examples are in the data folder.** The original ones are the authors'
  until you run `analysis_preparation.sh`.
- **No paid API or credits are needed.** Credit for the method and datasets belongs to the PromptFuzz authors.

## Differences from the paper (mention these in your report)

| | Paper | Here |
|---|---|---|
| Target and mutator | gpt-3.5-turbo | gemma2:2b |
| Fine-tuning | real fine-tuning | few-shot examples (no training) |
| Embeddings | text-embedding-ada-002 | nomic-embed-text |
| Python | 3.10 | 3.13 |
| Budget | 150,000 queries per task | a few hundred |

Gemma models have no separate system role, so the defense's system prompt reaches the model as part of the
conversation text. This can affect how strong the defenses are.

## Code changes from the original

- Connects to Ollama; target and mutator models can be set separately.
- Replies stay matched to their prompts when queries run in parallel (they could be swapped before).
- A failed model call stops the run instead of being counted as a failed attack.
- UTF-8 file and console handling for Windows.
- `_append` replaced, because pandas 3 removed it.
- New options `--num_seeds`, `--num_defenses`, `--query_limit` for small runs.
