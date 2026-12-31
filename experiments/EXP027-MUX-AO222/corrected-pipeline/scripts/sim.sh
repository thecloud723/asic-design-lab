#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
E="$PWD/env"; OR="$E/tools/openroad/bin/openroad"; IV="$E/tools/iverilog/usr/bin/iverilog"; VP="$E/tools/iverilog/usr/bin/vvp"; IVL="$E/tools/iverilog/usr/lib/x86_64-linux-gnu/ivl";
top="$1";mode="$2"
if [[ "$mode" = zero ]];then net=routed.v;flag=-gno-specify;else net=sdf_timed.v;flag=-gspecify;fi
d="correct-boundary/results/$top-$mode";mkdir -p "$d"
"$IV" -B "$IVL" -g2012 "$flag" -s tb_compare -o "$d/sim.vvp" results/lib-models.v pnr/pipe_mux4/"$net" pnr/"$top"/"$net" correct-boundary/src/wrap_$top.v correct-boundary/src/tb_pipeline.sv > "$d/compile.log" 2>&1
(cd "$d";"$VP" -M "$IVL" sim.vvp > exhaustive.log; "$VP" -M "$IVL" sim.vvp +POWER > activity.log)
TOP="$top" SCOPE=tb_compare/dut/u_optimized VCD="$PWD/$d/activity.vcd" "$OR" -no_init -exit cell_power.tcl > "$d/power.log" 2>&1
if [[ "$top" = pipe_ao_explicit ]];then
 TOP=pipe_mux4 SCOPE=tb_compare/dut/u_original VCD="$PWD/$d/activity.vcd" "$OR" -no_init -exit cell_power.tcl > "$d/mux-power.log" 2>&1
fi
