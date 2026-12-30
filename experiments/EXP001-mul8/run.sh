#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
EXP="$ROOT/experiments/EXP001-mul8"
cd "$ROOT"
bash "$EXP/run_synth.sh"
PYTHONPATH="$ROOT/tools/python" python "$EXP/check_function.py" | tee "$EXP/results/function_check.log"
"$ROOT/tools/openroad/bin/openroad" -no_init -exit "$EXP/run_pnr.tcl" 2>&1 | tee "$EXP/results/pnr.log"
QT_QPA_PLATFORM=offscreen PYTHONPATH="$ROOT/tools/python" python "$EXP/render_gds.py" 2>&1 | tee "$EXP/results/gds.log"
