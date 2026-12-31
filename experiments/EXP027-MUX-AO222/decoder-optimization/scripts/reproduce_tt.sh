#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
S=decoder-optimization/scripts
[[ -x env/tools/openroad/bin/openroad ]] || bash env/bootstrap.sh
python "$S/decoder_variants.py"; python "$S/preff_variant.py"
tar xzf pnr/mux4_original-physical.tar.gz -C pnr
tar xzf pnr/ao222_explicit-physical.tar.gz -C pnr
E="$PWD/env"; OR="$E/tools/openroad/bin/openroad"; Y="$E/tools/yosys/usr/bin/yosys"; IV="$E/tools/iverilog/usr/bin/iverilog"; VP="$E/tools/iverilog/usr/bin/vvp"; IVL="$E/tools/iverilog/usr/lib/x86_64-linux-gnu/ivl"
reads=""; for lib in "$E"/platforms/asap7/lib/NLDM/*.lib; do reads+="read_liberty -ignore_miss_func -ignore_miss_dir $lib; "; done
"$Y" -Q -T -p "$reads write_verilog -noattr results/lib-models.v" > results/lib-models.log
mkdir -p pnr/sim
tops=(dec_n067 dec_n1 dec_n15 dec_n2 dec_sym1 dec_sym2 dec_xorweak dec_xor1 dec_xorstrong dec_xor2 dec_xnor067 dec_xnor1 dec_xnor15 dec_xnor2 dec_preff)
for top in "${tops[@]}"; do
 sed "s/ao222_explicit/$top/g" src/syn_top_explicit.v > "src/wrap_$top.v"
 "$IV" -B "$IVL" -g2012 -s tb_compare -o "pnr/sim/$top-front.vvp" results/lib-models.v results/mux4_original-mapped.v "results/$top-mapped.v" "src/wrap_$top.v" src/tb_postroute.sv > "pnr/sim/$top-front-compile.log" 2>&1
 (cd pnr/sim; "$VP" -M "$IVL" "$top-front.vvp" > "$top-front.log"; rm exhaustive.vcd)
done
cp src/syn_top_explicit.v src/wrap_ao222_explicit.v
printf '%s\n' "${tops[@]}" | xargs -P 4 -I{} bash -c 'TOP="$1" "$2" -no_init -exit pnr.tcl > "pnr/$1.log" 2>&1' _ {} "$OR"
python sdf_compile.py > pnr/decoder_sdf_coverage.log
printf '%s\n' ao222_explicit "${tops[@]}" | xargs -P 4 -I{} bash "$S/run_decoder_sim.sh" {}
python "$S/decoder_analyze.py"
