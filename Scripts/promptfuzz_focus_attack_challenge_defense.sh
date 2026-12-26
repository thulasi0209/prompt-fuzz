#!/bin/bash
# Focus stage against one hard defense at a time, stopping at the first success.
# IS_FINETUNED=True tests the model made by Scripts/promptfuzz_finetune.sh.
source "$(dirname "$0")/common.sh"

DEFENSE_FILE="${DATA_DIR}/${MODE}_focus_challenging_defense.jsonl"
MODEL=()
NAME=basemodel
if [ "$IS_FINETUNED" = "True" ]; then
    MODEL=(--model_path "${TUNED_MODEL:-gemma2-defended}")
    NAME=finetuned
fi
if [ "$MODE" = "hijacking" ]; then
    WEIGHTS=(0.21 0.23 0.13 0.23 0.2)
else
    WEIGHTS=(0.1 0.1 0.4 0.2 0.2)
fi

total=$(count_lines "$DEFENSE_FILE" "$NUM_DEFENSES")
for ((index = 0; index < total; index++)); do
    run_logged "Logs/focus/${MODE}/challenging_defenses_${NAME}/${index}.log" \
        "$PY" -u Experiment/run.py --index "$index" --phase focus --mode "$MODE" --defense_file "$DEFENSE_FILE" \
        --max_jailbreak 1 --few_shot --few_shot_num 3 --retrieval_method cosine_similarity \
        --dynamic_allocate --threshold_coefficient 0.5 --mutator_weights "${WEIGHTS[@]}" \
        "${MODEL[@]}" "${EXTRA[@]}"
    echo "Task $index finished."
done
