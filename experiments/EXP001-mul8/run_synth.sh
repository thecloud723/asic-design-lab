#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
EXPDIR="$ROOT/experiments/EXP001-mul8"
cd "$EXPDIR"
mkdir -p results
YOSYS="$ROOT/tools/yosys/usr/bin/yosys"
ABC="$ROOT/tools/yosys/usr/bin/yosys-abc"
LIBDIR="$ROOT/platforms/asap7/lib/NLDM"
libs=()
for gz in "$LIBDIR"/*RVT_TT*.lib.gz; do
  f="${gz%.gz}"; gzip -dc "$gz" > "$f"
  libs+=("$f")
done
printf '%s\n' "${libs[@]}" > results/lib-list.txt
# ABC can read multiple liberty inputs in one optimization pass.
args=(); for lib in "${libs[@]}"; do args+=(-liberty "$lib"); done
libopts="${args[*]}"
reads=""; for lib in "${libs[@]}"; do reads+="read_liberty -lib $lib; "; done
"$YOSYS" -Q -T -l results/synth.log -p "$reads read_verilog mul8.v; synth -top mul8 -flatten -noabc; abc -exe $ABC $libopts; hilomap -singleton -hicell TIEHIx1_ASAP7_75t_R H -locell TIELOx1_ASAP7_75t_R L; clean; check; stat; write_verilog -noattr -noexpr results/mul8.v; write_json results/mul8.json"
