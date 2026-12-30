#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ENV="$PWD/env"; IV="$ENV/tools/iverilog/usr/bin/iverilog"; VP="$ENV/tools/iverilog/usr/bin/vvp"; IVL="$ENV/tools/iverilog/usr/lib/x86_64-linux-gnu/ivl"; OR="$ENV/tools/openroad/bin/openroad"
mkdir -p pnr/sim
python sdf_compile.py > pnr/sdf_coverage.log
for variant in free explicit; do
 case "$variant" in free) opt=ao222_optimized; wrap=src/syn_top.v;; explicit) opt=ao222_explicit; wrap=src/syn_top_explicit.v;; esac
 for mode in zero sdf; do
  if [[ "$mode" = zero ]]; then net=routed.v; flag=-gno-specify; else net=sdf_timed.v; flag=-gspecify; fi
  prefix="$variant-$mode"
  "$IV" -B "$IVL" -g2012 "$flag" -s tb_compare -o "pnr/sim/$prefix.vvp" results/lib-models.v "pnr/mux4_original/$net" "pnr/$opt/$net" "$wrap" src/tb_postroute.sv > "pnr/sim/$prefix-compile.log" 2>&1
  (cd pnr/sim; "$VP" -M "$IVL" "$prefix.vvp" > "$prefix-exhaustive.log"; mv exhaustive.vcd "$prefix-exhaustive.vcd"; "$VP" -M "$IVL" "$prefix.vvp" +POWER > "$prefix-activity.log"; mv activity.vcd "$prefix-activity.vcd")
  # Independent power with same routed RC, respective zero/SDF activity; all added CTS cells present.
  for scope in original optimized; do
    if [[ "$scope" = original ]]; then top=mux4_original; else top="$opt"; fi
    TOP="$top" SCOPE="tb_compare/dut/u_$scope" VCD="$PWD/pnr/sim/$prefix-activity.vcd" "$OR" -no_init -exit pnr_power.tcl > "pnr/sim/$prefix-$scope-power.log" 2>&1
  done
 done
done
