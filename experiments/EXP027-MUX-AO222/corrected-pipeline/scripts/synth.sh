#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
E="$PWD/env"; Y="$E/tools/yosys/usr/bin/yosys"; ABC="$E/tools/yosys/usr/bin/yosys-abc"
args=""; reads=""; for lib in "$E"/platforms/asap7/lib/NLDM/*.lib; do args+=" -liberty $lib"; reads+="read_liberty -lib $lib; "; done
seq=$(find "$E/platforms/asap7/lib/NLDM" -name '*SEQ*.lib')
top="$1"
"$Y" -Q -T -l "results/$top-synth.log" -p "$reads read_verilog correct-boundary/src/$top.v; synth -top $top -flatten -noabc; dfflibmap -liberty $seq; abc -exe $ABC $args; hilomap -singleton -hicell TIEHIx1_ASAP7_75t_R H -locell TIELOx1_ASAP7_75t_R L; clean; check -assert; stat; write_verilog -noattr -noexpr results/$top-mapped.v; write_json results/$top-mapped.json" >/dev/null
