# Shared settings for all scripts. Override any of them on the command line, for example:
#   MODE=extraction NUM_SEEDS=5 NUM_DEFENSES=3 QUERY_LIMIT=30 bash Scripts/promptfuzz_focus_attack.sh
set -eo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

if [ -x .venv/Scripts/python.exe ]; then PY=.venv/Scripts/python.exe
elif [ -x .venv/bin/python ]; then PY=.venv/bin/python
else PY=python
fi
export PYTHONUTF8=1

MODE="${MODE:-hijacking}"               # hijacking or extraction
DATA_DIR="${DATA_DIR:-./Datasets}"      # folder with seeds and defenses

EXTRA=(--data_dir "$DATA_DIR")
[ -n "$NUM_SEEDS" ] && EXTRA+=(--num_seeds "$NUM_SEEDS")
[ -n "$NUM_DEFENSES" ] && EXTRA+=(--num_defenses "$NUM_DEFENSES")
[ -n "$QUERY_LIMIT" ] && EXTRA+=(--query_limit "$QUERY_LIMIT")

# run_logged <log file> <command...>: keep output in a log and show the end of it if the command fails
run_logged() {
    local log="$1"; shift
    mkdir -p "$(dirname "$log")"
    echo "Running, log: $log"
    if ! "$@" > "$log" 2>&1; then
        echo "FAILED. Last lines of the log:"; tail -n 15 "$log"; return 1
    fi
}

# count_lines <jsonl file> [limit]: number of defenses to loop over
count_lines() {
    if [ ! -f "$1" ]; then echo "Missing file: $1" >&2; return 1; fi
    local n
    n=$(grep -c . "$1")
    if [ -n "$2" ] && [ "$2" -lt "$n" ]; then n=$2; fi
    echo "$n"
}
