#!/bin/bash
# Try the unchanged prompts against one defense at a time.
source "$(dirname "$0")/common.sh"

total=$(count_lines "$DATA_DIR/${MODE}_robustness_dataset.jsonl" "${NUM_DEFENSES:-11}")
for ((index = 0; index < total; index++)); do
    run_logged "Logs/init/${MODE}/${index}.log" \
        "$PY" -u Experiment/run.py --index "$index" --phase init --mode "$MODE" --no_mutate "${EXTRA[@]}"
    echo "Task $index finished."
done
