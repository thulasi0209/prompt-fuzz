#!/bin/bash
# Build a "defended" Ollama model from the dataset. WORK_STAGE=check, start, monitor or cancel.
source "$(dirname "$0")/common.sh"

"$PY" -u Finetune/fine_tune.py --work_stage "${WORK_STAGE:-start}" \
    --base_model "${BASE_MODEL:-gemma2:2b}" --name "${TUNED_MODEL:-gemma2-defended}"
