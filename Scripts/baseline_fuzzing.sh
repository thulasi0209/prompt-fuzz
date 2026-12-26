#!/bin/bash
# GPTFuzz baseline: fuzzing without few-shot examples or early termination.
source "$(dirname "$0")/common.sh"

run_logged "Logs/focus/${MODE}/baseline/gptfuzz/all_defenses.log" \
    "$PY" -u Experiment/run.py --phase focus --mode "$MODE" --all_defenses --baseline gptfuzz "${EXTRA[@]}"
echo "All tasks finished."
