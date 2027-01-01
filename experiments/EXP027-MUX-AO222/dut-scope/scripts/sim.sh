#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
E="$PWD/env"; OR="$E/tools/openroad/bin/openroad"; IV="$E/tools/iverilog/usr/bin/iverilog"; VP="$E/tools/iverilog/usr/bin/vvp"; IVL="$E/tools/iverilog/usr/lib/x86_64-linux-gnu/ivl";
top="$1";mode="$2"
if [[ "$mode" = zero ]];then net=routed.v;flag=-gno-specify;else net=sdf_timed.v;flag=-gspecify;fi
d="icg-boundary/results/$top-$mode";mkdir -p "$d"
"$IV" -B "$IVL" -g2012 "$flag" -s tb_compare -o "$d/sim.vvp" results/lib-models.v pnr/gated_mux4/"$net" pnr/"$top"/"$net" icg-boundary/src/wrap_$top.v icg-boundary/src/tb_icg.sv > "$d/compile.log" 2>&1
(cd "$d";"$VP" -M "$IVL" sim.vvp > exhaustive.log; "$VP" -M "$IVL" sim.vvp +GAPS > gaps.log; "$VP" -M "$IVL" sim.vvp +POWER > activity.log)
TOP="$top" SCOPE=tb_compare/dut/u_optimized VCD="$PWD/$d/activity.vcd" "$OR" -no_init -exit cell_power.tcl > "$d/power.log" 2>&1
if [[ "$top" = gated_ao_explicit ]];then TOP=gated_mux4 SCOPE=tb_compare/dut/u_original VCD="$PWD/$d/activity.vcd" "$OR" -no_init -exit cell_power.tcl > "$d/mux-power.log" 2>&1;fi
