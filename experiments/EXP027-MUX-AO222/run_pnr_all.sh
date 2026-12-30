#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p pnr
OR="$PWD/env/tools/openroad/bin/openroad"
# Original pin placements fixed and sourced into both alternatives.
TOP=mux4_original "$OR" -no_init -exit pnr.tcl > pnr/mux4_original.log 2>&1
for top in ao222_optimized ao222_explicit; do
 TOP="$top" "$OR" -no_init -exit pnr.tcl > "pnr/$top.log" 2>&1
done
bash run_postroute.sh
python pnr_analyze.py
python wave_postroute.py
