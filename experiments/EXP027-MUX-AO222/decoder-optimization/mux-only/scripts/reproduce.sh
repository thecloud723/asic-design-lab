#!/bin/bash
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"
cd "$S/../../.."
[[ -x env/tools/openroad/bin/openroad ]] || bash env/bootstrap.sh
E="$PWD/env"; Y="$E/tools/yosys/usr/bin/yosys"; ABC="$E/tools/yosys/usr/bin/yosys-abc"; OR="$E/tools/openroad/bin/openroad"
IV="$E/tools/iverilog/usr/bin/iverilog"; VP="$E/tools/iverilog/usr/bin/vvp"; IVL="$E/tools/iverilog/usr/lib/x86_64-linux-gnu/ivl"
# First reproduce the original and V4 activity plus physical ODBs if absent.
if [[ ! -f power-audit/dec_n1-sdf/activity.vcd || ! -f power-audit/dec_n1-zero/activity.vcd ]]; then
 bash decoder-optimization/power-audit/scripts/reproduce.sh
fi
cp "$S/../src/"*.v "$S/../src/"*.sv src/
cp "$S"/{isolated_pnr.tcl,isolated_sdf.py,cell_power.tcl} .
mkdir -p mux-audit/{zero,sdf,isolated}
args=""; reads=""; for lib in "$E"/platforms/asap7/lib/NLDM/*.lib; do args+=" -liberty $lib"; reads+="read_liberty -lib $lib; "; done
seq=$(find "$E/platforms/asap7/lib/NLDM" -name '*SEQ*.lib')
for top in isolated_mux4 isolated_ao222; do
 "$Y" -Q -T -l "results/$top-synth.log" -p "$reads read_verilog src/$top.v; synth -top $top -flatten -noabc; dfflibmap -liberty $seq; abc -exe $ABC $args; hilomap -singleton -hicell TIEHIx1_ASAP7_75t_R H -locell TIELOx1_ASAP7_75t_R L; clean; check -assert; stat; write_verilog -noattr -noexpr results/$top-mapped.v" >/dev/null
 TOP="$top" "$OR" -no_init -exit isolated_pnr.tcl > "pnr/$top.log" 2>&1
done
python isolated_sdf.py > mux-audit/isolated/sdf_coverage.log
for mode in zero sdf; do
 TOP=mux4_original SCOPE=tb_compare/dut/u_original VCD="$PWD/power-audit/dec_n1-$mode/activity.vcd" "$OR" -no_init -exit cell_power.tcl > mux-audit/$mode/cell_power.log 2>&1
 if [[ "$mode" = zero ]]; then net=routed.v; flag=-gno-specify; else net=sdf_timed.v; flag=-gspecify; fi
 dir="mux-audit/isolated/$mode";mkdir -p "$dir"
 "$IV" -B "$IVL" -g2012 "$flag" -s tb_iso -o "$dir/sim.vvp" results/lib-models.v pnr/isolated_mux4/"$net" pnr/isolated_ao222/"$net" src/tb_isolated.sv
 (cd "$dir"; "$VP" -M "$IVL" sim.vvp > exhaustive.log; "$VP" -M "$IVL" sim.vvp +POWER > activity.log)
 for pair in 'isolated_mux4 u_mux' 'isolated_ao222 u_ao';do read -r top scope <<<"$pair"; TOP="$top" SCOPE="tb_iso/$scope" VCD="$PWD/$dir/activity.vcd" "$OR" -no_init -exit cell_power.tcl > "$dir/$top-power.log" 2>&1; done
done
python "$S/summary.py"
