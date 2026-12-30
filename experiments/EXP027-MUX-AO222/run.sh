#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$PWD"; ENV="$ROOT/env"; mkdir -p results
IV="$ENV/tools/iverilog/usr/bin/iverilog"
VVP="$ENV/tools/iverilog/usr/bin/vvp"
IVL="$ENV/tools/iverilog/usr/lib/x86_64-linux-gnu/ivl"
YOSYS="$ENV/tools/yosys/usr/bin/yosys"
ABC="$ENV/tools/yosys/usr/bin/yosys-abc"
OR="$ENV/tools/openroad/bin/openroad"
LIBDIR="$ENV/platforms/asap7/lib/NLDM"
"$IV" -B "$IVL" -g2012 -s tbtop -o results/original_tb.vvp src/mux4_original.v src/ao222_optimized.v src/syn_top.v src/tbtop.v
(cd results; "$VVP" -M "$IVL" original_tb.vvp > original_tb.log)
args=""; reads=""; for lib in "$LIBDIR"/*.lib; do args+=" -liberty $lib"; reads+="read_liberty -lib $lib; "; done
seq=$(find "$LIBDIR" -name '*SEQ*.lib')
for top in mux4_original ao222_optimized ao222_explicit; do
 "$YOSYS" -Q -T -l "results/$top-synth.log" -p "$reads read_verilog src/$top.v; synth -top $top -flatten -noabc; dfflibmap -liberty $seq; abc -exe $ABC $args; hilomap -singleton -hicell TIEHIx1_ASAP7_75t_R H -locell TIELOx1_ASAP7_75t_R L; clean; check -assert; stat; write_verilog -noattr -noexpr results/$top-mapped.v; write_json results/$top-mapped.json" > /dev/null
 TOP="$top" "$OR" -no_init -exit sta.tcl > "results/$top-sta.log" 2>&1
done
reads=""
for lib in "$LIBDIR"/*.lib; do reads+="read_liberty -ignore_miss_func -ignore_miss_dir $lib; "; done
"$YOSYS" -Q -T -p "$reads write_verilog -noattr results/lib-models.v" > results/lib-models.log
for mode in rtl gate explicit; do
 case "$mode" in
 rtl) files=(src/mux4_original.v src/ao222_optimized.v src/syn_top.v);;
 gate) files=(results/lib-models.v results/mux4_original-mapped.v results/ao222_optimized-mapped.v src/syn_top.v);;
 explicit) files=(results/lib-models.v results/mux4_original-mapped.v results/ao222_explicit-mapped.v src/syn_top_explicit.v);;
 esac
 "$IV" -B "$IVL" -g2012 -s tb_compare -o "results/$mode.vvp" "${files[@]}" src/tb_compare.sv
 (cd results; "$VVP" -M "$IVL" "$mode.vvp" > "$mode-exhaustive.log"; mv exhaustive.vcd "$mode-exhaustive.vcd"; "$VVP" -M "$IVL" "$mode.vvp" +POWER > "$mode-activity.log"; mv activity.vcd "$mode-activity.vcd")
done
TOP=mux4_original SCOPE=tb_compare/dut/u_original "$OR" -no_init -exit power.tcl > results/mux4_original-power.log 2>&1
TOP=ao222_optimized SCOPE=tb_compare/dut/u_optimized "$OR" -no_init -exit power.tcl > results/ao222_optimized-power.log 2>&1
TOP=ao222_explicit SCOPE=tb_compare/dut/u_optimized "$OR" -no_init -exit power_explicit.tcl > results/ao222_explicit-power.log 2>&1
MPLCONFIGDIR=/tmp/mux-mplconfig python analyze.py
for f in results/*activity.vcd; do gzip -9 -c "$f" > "$f.gz"; done
