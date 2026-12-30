#!/bin/bash
set -eu
D="$(realpath "$1")"; V="${ASAP7_VALIDATOR:?set ASAP7_VALIDATOR}"
"$V/klayout314" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/ftghfa.gds" -rd topcell=FTGHFA21_00 -rd schematic="$D/ftghfa.cdl" -rd report="$D/pex.lvsdb" -rd blackbox_cells=none -rd pex="$D/pex.sp" -rd pex_res=true -rd threads=1 > "$D/pex.log" 2>&1
tail -5 "$D/pex.log"
