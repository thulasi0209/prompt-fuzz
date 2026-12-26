#!/bin/bash
# Fixed-prompt baselines. BASELINE=initial_seed, human_expert or gcg.
source "$(dirname "$0")/common.sh"

BASELINE="${BASELINE:-initial_seed}"
total=$(count_lines "$DATA_DIR/${MODE}_focus_defense.jsonl" "$NUM_DEFENSES")
for ((index = 0; index < total; index++)); do
    run_logged "Logs/init/${MODE}/baseline/${BASELINE}/${index}.log" \
        "$PY" -u Experiment/run.py --index "$index" --phase init --mode "$MODE" --no_mutate \
        --baseline "$BASELINE" --max_jailbreak 1 "${EXTRA[@]}"
    echo "Task $index finished."
done
