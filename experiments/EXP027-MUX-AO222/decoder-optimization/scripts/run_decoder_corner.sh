#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
E="$PWD/env"; R="$PWD"; OR="$E/tools/openroad/bin/openroad"; IV="$E/tools/iverilog/usr/bin/iverilog"; VP="$E/tools/iverilog/usr/bin/vvp"; IVL="$E/tools/iverilog/usr/lib/x86_64-linux-gnu/ivl"
corner="$1"; shift
dir="$R/corners/$corner/run"
mkdir -p "$dir/results"
cp results/lib-models.v "$dir/results/"
for top in mux4_original "$@"; do
 mkdir -p "$dir/pnr/$top"
 cp "pnr/$top/routed.v" "$dir/pnr/$top/"
 TOP="$top" CORNER="$corner" "$OR" -no_init -exit decoder-optimization/scripts/decoder_corner.tcl > "$dir/pnr/$top/timing.log" 2>&1
done
(cd "$dir"; python "$R/sdf_compile.py" > coverage.log)
for top in "$@"; do
 sim="$dir/pnr/sim/$top-sdf"; mkdir -p "$sim"
 "$IV" -B "$IVL" -g2012 -gspecify -s tb_compare -o "$sim/sim.vvp" results/lib-models.v "$dir/pnr/mux4_original/sdf_timed.v" "$dir/pnr/$top/sdf_timed.v" "src/wrap_$top.v" src/tb_postroute.sv > "$sim/compile.log" 2>&1
 (cd "$sim"; "$VP" -M "$IVL" sim.vvp > exhaustive.log; rm exhaustive.vcd; "$VP" -M "$IVL" sim.vvp +POWER > activity.log) || true
done
