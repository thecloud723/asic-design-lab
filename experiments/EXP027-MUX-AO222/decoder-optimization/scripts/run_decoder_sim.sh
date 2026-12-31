#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
E="$PWD/env"; OR="$E/tools/openroad/bin/openroad"; IV="$E/tools/iverilog/usr/bin/iverilog"; VP="$E/tools/iverilog/usr/bin/vvp"; IVL="$E/tools/iverilog/usr/lib/x86_64-linux-gnu/ivl"
top="$1"
for mode in zero sdf; do
 if [[ "$mode" = zero ]]; then net=routed.v; flag=-gno-specify; else net=sdf_timed.v; flag=-gspecify; fi
 dir="pnr/sim/$top-$mode"; mkdir -p "$dir"
 "$IV" -B "$IVL" -g2012 "$flag" -s tb_compare -o "$dir/sim.vvp" results/lib-models.v "pnr/mux4_original/$net" "pnr/$top/$net" "src/wrap_$top.v" src/tb_postroute.sv > "$dir/compile.log" 2>&1
 (cd "$dir"; "$VP" -M "$IVL" sim.vvp > exhaustive.log; rm exhaustive.vcd; "$VP" -M "$IVL" sim.vvp +POWER > activity.log)
 TOP="$top" SCOPE="tb_compare/dut/u_optimized" VCD="$PWD/$dir/activity.vcd" "$OR" -no_init -exit pnr_power.tcl > "$dir/power.log" 2>&1
done
