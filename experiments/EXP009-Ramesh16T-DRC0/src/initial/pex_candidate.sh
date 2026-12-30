#!/bin/bash
set -euo pipefail
R=$(cd "$(dirname "$0")";pwd)
D=$R/layout/$1
V="${ASAP7_VALIDATOR:?Set ASAP7_VALIDATOR to public validator directory}"
"$R/pex_env/klayout30" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/fa16_12t.gds" -rd topcell=FA16_RAMESH_2026 -rd schematic="$D/fa16_12t.cdl" -rd report="$D/pex.lvsdb" -rd blackbox_cells=none -rd pex="$D/pex.sp" -rd pex_res=true -rd threads=2 > "$D/pex.log" 2>&1
tail -8 "$D/pex.log"
test -s "$D/pex.sp"
