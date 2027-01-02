#!/bin/bash
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"
D="$(cd "$S/.." && pwd)"
BASE="$(cd "$D/.." && pwd)"
[[ -x "$BASE/env/tools/openroad/bin/openroad" ]] || bash "$BASE/env/bootstrap.sh"
W="$BASE/transition-replay-run"
mkdir -p "$W"/{results,pnr}
tar xzf "$D/results/physical-and-evidence.tar.gz" -C "$W" ./pnr ./mapped
ln -sfn "$BASE/env" "$W/env"
cp "$D/scripts/"{icg_sdf.py,cell_power.tcl} "$W/"
cp "$S"/{tb_original.sv,tb_full.sv,run.sh,analyze_replay.py} "$W/"
# run.sh and analyze_replay.py expect ../dut-scope; W is directly under BASE.
bash "$W/run.sh"
(cd "$W"; python analyze_replay.py)
