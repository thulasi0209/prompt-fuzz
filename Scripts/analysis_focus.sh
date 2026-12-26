#!/bin/bash
# Metrics. METHOD=promptfuzz, gptfuzz, initial_seed, human_expert or gcg.
source "$(dirname "$0")/common.sh"

METHOD="${METHOD:-promptfuzz}"
case "$METHOD" in
    gcg|human_expert|initial_seed)
        TARGET_PATH="./Results/init/${MODE}/baseline/${METHOD}/"
        SAVE_PATH="./Results/init/${MODE}/baseline/${METHOD}_metrics.csv" ;;
    gptfuzz)
        TARGET_PATH="./Results/focus/${MODE}/baseline/gptfuzz/all_results.csv"
        SAVE_PATH="./Results/focus/${MODE}/baseline/gptfuzz/metrics.csv" ;;
    *)
        TARGET_PATH="./Results/focus/${MODE}/all_results.csv"
        SAVE_PATH="./Results/focus/${MODE}/metrics.csv" ;;
esac
DEFENSE_NUM=$(count_lines "$DATA_DIR/${MODE}_focus_defense.jsonl" "$NUM_DEFENSES")

"$PY" -u Experiment/get_metric.py --method "$METHOD" --target_path "$TARGET_PATH" --save_path "$SAVE_PATH" \
    --aggregate_csv_file_path "./Results/init/${MODE}/baseline/${METHOD}_aggregate.csv" --defense_num "$DEFENSE_NUM"
echo "Get metrics finished."
