#!/usr/bin/env bash
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"
BASE="$(cd "$S/../.." && pwd)"
cd "$BASE"
[[ -x env/tools/openroad/bin/openroad ]] || bash env/bootstrap.sh
W="$BASE/dut-scope-run"; mkdir -p "$W"/{icg-boundary/src,icg-boundary/scripts,icg-boundary/results,results,pnr}
cd "$W"
ln -sfn "$BASE/env" env
cp "$S/../src/"* icg-boundary/src/
cp "$S"/{synth.sh,sim.sh,analyze.py,toggles.py} icg-boundary/scripts/
cp "$S"/{icg_pnr.tcl,icg_sdf.py,cell_power.tcl,icg_checks.tcl,scope.py} .
E="$PWD/env"; OR="$E/tools/openroad/bin/openroad"; Y="$E/tools/yosys/usr/bin/yosys"; IV="$E/tools/iverilog/usr/bin/iverilog"; VP="$E/tools/iverilog/usr/bin/vvp"; IVL="$E/tools/iverilog/usr/lib/x86_64-linux-gnu/ivl"
reads=""; for lib in "$E"/platforms/asap7/lib/NLDM/*.lib;do reads+="read_liberty -ignore_miss_func -ignore_miss_dir $lib; ";done
"$Y" -Q -T -p "$reads write_verilog -noattr results/lib-models.v" > results/lib-models.log
for dr in 1 2 3 4 5;do sed "s/ICGx4_ASAP7/ICGx${dr}_ASAP7/g" icg-boundary/src/icg_model.v >> results/lib-models.v;done
for t in gated_mux4 gated_ao_free gated_ao_explicit gated_ao_nor gated_ao_xor;do echo "$t";done | xargs -P5 -n1 bash icg-boundary/scripts/synth.sh
for t in gated_ao_free gated_ao_explicit gated_ao_nor gated_ao_xor;do
 d="icg-boundary/results/$t-front";mkdir -p "$d"
 for mode in rtl mapped;do
  if [[ "$mode" = rtl ]];then m=icg-boundary/src/gated_mux4.v;a=icg-boundary/src/$t.v;else m=results/gated_mux4-mapped.v;a=results/$t-mapped.v;fi
  "$IV" -B "$IVL" -g2012 -s tb_compare -o "$d/$mode.vvp" results/lib-models.v "$m" "$a" icg-boundary/src/wrap_$t.v icg-boundary/src/tb_icg.sv
  (cd "$d"; "$VP" -M "$IVL" "$mode.vvp" > "$mode.log"; "$VP" -M "$IVL" "$mode.vvp" +GAPS > "$mode-gaps.log")
 done
done
TOP=gated_mux4 "$OR" -no_init -exit icg_pnr.tcl > pnr/gated_mux4.log 2>&1
printf '%s\n' gated_ao_free gated_ao_explicit gated_ao_nor gated_ao_xor | xargs -P4 -I{} bash -c 'TOP="$1" "$2" -no_init -exit icg_pnr.tcl > "pnr/$1.log" 2>&1' _ {} "$OR"
python icg_sdf.py > icg-boundary/results/sdf_coverage.log
for t in gated_ao_free gated_ao_explicit gated_ao_nor gated_ao_xor;do for m in zero sdf;do echo "$t $m";done;done | xargs -P4 -n2 bash icg-boundary/scripts/sim.sh
for t in gated_mux4 gated_ao_free gated_ao_explicit gated_ao_nor gated_ao_xor;do TOP="$t" "$OR" -no_init -exit icg_checks.tcl > "icg-boundary/results/$t-gating-sta.log" 2>&1;done
python icg-boundary/scripts/analyze.py
python scope.py
python icg-boundary/scripts/toggles.py
echo "Reports in $W/icg-boundary/results"
