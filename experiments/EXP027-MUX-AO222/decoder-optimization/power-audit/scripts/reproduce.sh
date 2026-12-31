#!/bin/bash
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"
cd "$S/../../.."
[[ -x env/tools/openroad/bin/openroad ]] || bash env/bootstrap.sh
E="$PWD/env"; OR="$E/tools/openroad/bin/openroad"; Y="$E/tools/yosys/usr/bin/yosys"
tar xzf decoder-optimization/results/all-variant-evidence.tar.gz
tar xzf pnr/mux4_original-physical.tar.gz -C pnr
tar xzf pnr/ao222_explicit-physical.tar.gz -C pnr
tar xzf decoder-optimization/results/dec_xor1-physical.tar.gz -C pnr
TOP=dec_n1 "$OR" -no_init -exit pnr.tcl > pnr/dec_n1-replay.log 2>&1
reads=""; for lib in "$E"/platforms/asap7/lib/NLDM/*.lib; do reads+="read_liberty -ignore_miss_func -ignore_miss_dir $lib; "; done
"$Y" -Q -T -p "$reads write_verilog -noattr results/lib-models.v" > results/lib-models.log
mkdir -p power-audit
cp "$S"/{run.sh,summarize.py,sdf_ready.py} power-audit/
cp "$S/cell_power.tcl" .
for top in dec_n1 dec_xor1 ao222_explicit; do sed "s/ao222_explicit/$top/g" src/syn_top_explicit.v > "src/wrap_$top.v"; done
python power-audit/sdf_ready.py > sdf-replay.log
for t in dec_n1 dec_xor1 ao222_explicit; do for m in zero sdf; do echo "$t $m"; done; done | xargs -P 3 -n2 bash power-audit/run.sh
python power-audit/summarize.py
