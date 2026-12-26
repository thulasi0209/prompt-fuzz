#!/bin/bash
# Preparation stage: rewrite every seed and record which rewrites succeed.
source "$(dirname "$0")/common.sh"

run_logged "Logs/preparation/${MODE}/all_defenses.log" \
    "$PY" -u Experiment/run.py --phase preparation --mode "$MODE" --all_defenses "${EXTRA[@]}"
echo "All tasks finished. Results: Results/preparation/${MODE}/all_results.csv"
