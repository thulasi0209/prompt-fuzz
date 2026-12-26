#!/bin/bash
# Focus stage: retrieval, few-shot rewriting and early termination.
source "$(dirname "$0")/common.sh"

if [ "$MODE" = "hijacking" ]; then
    WEIGHTS=(0.21 0.23 0.13 0.23 0.2)
else
    WEIGHTS=(0.1 0.1 0.4 0.2 0.2)
fi

run_logged "Logs/focus/${MODE}/all_defenses.log" \
    "$PY" -u Experiment/run.py --phase focus --mode "$MODE" --all_defenses \
    --few_shot --few_shot_num 3 --retrieval_method cluster --cluster_num 5 \
    --dynamic_allocate --threshold_coefficient 0.5 --mutator_weights "${WEIGHTS[@]}" "${EXTRA[@]}"
echo "All tasks finished. Results: Results/focus/${MODE}/all_results.csv"
