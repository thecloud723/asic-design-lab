#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
E="$PWD/env"; OR="$E/tools/openroad/bin/openroad"; Y="$E/tools/yosys/usr/bin/yosys"; IV="$E/tools/iverilog/usr/bin/iverilog"; VP="$E/tools/iverilog/usr/bin/vvp"; IVL="$E/tools/iverilog/usr/lib/x86_64-linux-gnu/ivl"
reads=""; for lib in "$E"/platforms/asap7/lib/NLDM/*.lib;do reads+="read_liberty -ignore_miss_func -ignore_miss_dir $lib; ";done
"$Y" -Q -T -p "$reads write_verilog -noattr results/lib-models.v" > results/lib-models.log
for dr in 1 2 3 4 5;do sed "s/ICGx4_ASAP7/ICGx${dr}_ASAP7/g" ../dut-scope/src/icg_model.v >> results/lib-models.v;done
python icg_sdf.py > results/sdf_coverage.log
for trace in original full;do
  for mode in zero sdf;do
    if [[ "$mode" == zero ]];then net=routed.v;flag=-gno-specify;else net=sdf_timed.v;flag=-gspecify;fi
    d="$PWD/results/$trace-$mode";mkdir -p "$d"
    "$IV" -B "$IVL" -g2012 "$flag" -s tb_compare -o "$d/sim.vvp" results/lib-models.v pnr/gated_mux4/"$net" pnr/gated_ao_free/"$net" ../dut-scope/src/wrap_gated_ao_free.v tb_$trace.sv > "$d/compile.log" 2>&1
    (cd "$d";"$VP" -M "$IVL" sim.vvp +POWER > activity.log)
    for top in gated_mux4 gated_ao_free;do
      if [[ "$top" == gated_mux4 ]];then scope=u_original;else scope=u_optimized;fi
      TOP="$top" SCOPE=tb_compare/dut/$scope VCD="$d/activity.vcd" "$OR" -no_init -exit cell_power.tcl > "$d/$top-power.log" 2>&1
    done
  done
done
