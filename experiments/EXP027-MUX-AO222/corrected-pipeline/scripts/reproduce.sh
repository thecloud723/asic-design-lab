#!/bin/bash
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"
cd "$S/../.."
# scripts live in corrected-pipeline/scripts, EXP027 is two levels above
[[ -x env/tools/openroad/bin/openroad ]] || bash env/bootstrap.sh
mkdir -p correct-boundary/{src,scripts,results}
cp "$S"/{generate.py,synth.sh,sim.sh,analyze.py,toggles.py,plot.py} correct-boundary/scripts/
cp "$S"/{pipeline_pnr.tcl,pipeline_sdf.py,cell_power.tcl} .
python correct-boundary/scripts/generate.py
E="$PWD/env"; OR="$E/tools/openroad/bin/openroad"; Y="$E/tools/yosys/usr/bin/yosys"; IV="$E/tools/iverilog/usr/bin/iverilog"; VP="$E/tools/iverilog/usr/bin/vvp"; IVL="$E/tools/iverilog/usr/lib/x86_64-linux-gnu/ivl";
reads="";for lib in "$E"/platforms/asap7/lib/NLDM/*.lib;do reads+="read_liberty -ignore_miss_func -ignore_miss_dir $lib; ";done
"$Y" -Q -T -p "$reads write_verilog -noattr results/lib-models.v" > results/lib-models.log
for t in pipe_mux4 pipe_ao_free pipe_ao_explicit pipe_ao_nor pipe_ao_xor;do echo "$t";done|xargs -P 5 -n1 bash correct-boundary/scripts/synth.sh
for t in pipe_ao_free pipe_ao_explicit pipe_ao_nor pipe_ao_xor; do 
 d="correct-boundary/results/$t-front";mkdir -p "$d"
 for mode in rtl mapped;do
  if [[ "$mode" = rtl ]];then m=correct-boundary/src/pipe_mux4.v; a=correct-boundary/src/$t.v;else m=results/pipe_mux4-mapped.v;a=results/$t-mapped.v;fi
  "$IV" -B "$IVL" -g2012 -s tb_compare -o "$d/$mode.vvp" results/lib-models.v "$m" "$a" correct-boundary/src/wrap_$t.v correct-boundary/src/tb_pipeline.sv
  (cd "$d"; "$VP" -M "$IVL" "$mode.vvp" > "$mode.log";rm exhaustive.vcd)
 done
done
TOP=pipe_mux4 "$OR" -no_init -exit pipeline_pnr.tcl > pnr/pipe_mux4.log 2>&1
printf '%s\n' pipe_ao_free pipe_ao_explicit pipe_ao_nor pipe_ao_xor | xargs -P 4 -I{} bash -c 'TOP="$1" "$2" -no_init -exit pipeline_pnr.tcl > "pnr/$1.log" 2>&1' _ {} "$OR"
python pipeline_sdf.py > correct-boundary/results/sdf_coverage.log
for t in pipe_ao_free pipe_ao_explicit pipe_ao_nor pipe_ao_xor;do for m in zero sdf;do echo "$t $m";done;done | xargs -P 4 -n2 bash correct-boundary/scripts/sim.sh
python correct-boundary/scripts/analyze.py
python correct-boundary/scripts/toggles.py
MPLCONFIGDIR=/tmp/pipeline-mpl python correct-boundary/scripts/plot.py
