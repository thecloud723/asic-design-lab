#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
S=decoder-optimization/scripts
BASE=https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/ab3f839e9229a2276ae3d50084233c7431d7bd2b/flow/platforms/asap7/lib/NLDM
for co in FF SS; do
 mkdir -p "corners/$co"
 for p in env/platforms/asap7/lib/NLDM/*TT*.lib.gz env/platforms/asap7/lib/NLDM/*SEQ*TT*.lib; do
  n=$(basename "$p"); n="${n/_TT_/_${co}_}"
  [[ "$n" != *SIMPLE_RVT_FF* ]] || n=asap7sc7p5t_SIMPLE_RVT_FF_nldm_250407.lib.gz
  curl -fLsS --retry 2 "$BASE/$n" -o "corners/$co/$n"
  if [[ "$n" == *.gz ]]; then gzip -dc "corners/$co/$n" > "corners/$co/${n%.gz}"; fi
 done
done
for co in FF SS; do
 bash "$S/run_decoder_corner.sh" "$co" ao222_explicit dec_n1 dec_sym1 dec_xor1 dec_xorstrong dec_xnor067 dec_preff
done
python "$S/analyze_corner.py"
E="$PWD/env"; IV="$E/tools/iverilog/usr/bin/iverilog"; VP="$E/tools/iverilog/usr/bin/vvp"; IVL="$E/tools/iverilog/usr/lib/x86_64-linux-gnu/ivl"
D="$PWD/corners/SS/run"; O="$D/late"; mkdir -p "$O"
"$IV" -B "$IVL" -g2012 -gspecify -s tb_compare -o "$O/preff.vvp" results/lib-models.v "$D/pnr/mux4_original/sdf_timed.v" "$D/pnr/dec_preff/sdf_timed.v" src/wrap_dec_preff.v "$S/tb_postroute_late.sv" >"$O/compile.log" 2>&1
(cd "$O"; "$VP" -M "$IVL" preff.vvp > exhaustive.log; "$VP" -M "$IVL" preff.vvp +POWER > activity.log)
