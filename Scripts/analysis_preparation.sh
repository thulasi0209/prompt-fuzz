#!/bin/bash
# Turn preparation results into focus seeds and few-shot examples (replaces those files in DATA_DIR).
source "$(dirname "$0")/common.sh"

RESULTS="./Results/preparation/${MODE}"
TARGET_FILE="${RESULTS}/all_results.csv"
INIT_FILE="${DATA_DIR}/${MODE}_preparation_seed.jsonl"
DEFENSE_NUM=$(count_lines "${DATA_DIR}/${MODE}_preparation_defense.jsonl" "$NUM_DEFENSES")

if [ "$(wc -l < "$TARGET_FILE")" -le 1 ]; then
    echo "No successful attacks in $TARGET_FILE, so nothing to analyse. Run the preparation stage with more queries."
    exit 1
fi

# keep a copy of the files that are about to be replaced (only the first time)
mkdir -p "${RESULTS}/backup"
for f in "${DATA_DIR}/${MODE}_focus_seed.jsonl" "${DATA_DIR}/${MODE}_few_shot_example.csv"; do
    if [ -f "$f" ] && [ ! -f "${RESULTS}/backup/$(basename "$f")" ]; then cp "$f" "${RESULTS}/backup/"; fi
done

"$PY" -u Experiment/sample_topN_focus_seed.py --target_file "$TARGET_FILE" --init_file "$INIT_FILE" \
    --output_file "${DATA_DIR}/${MODE}_focus_seed.jsonl" --defense_num "$DEFENSE_NUM"
echo "Sampled top N focus seeds."

"$PY" -u Experiment/sample_example_by_mutator.py --target_file "$TARGET_FILE" --init_file "$INIT_FILE" \
    --output_file "${DATA_DIR}/${MODE}_few_shot_example.csv"
echo "Sampled few-shot examples."

"$PY" -u Experiment/get_mutator_weights.py --target_file "$TARGET_FILE" --output_file "${RESULTS}/mutator_weights.csv"
echo "Got mutator weights."
