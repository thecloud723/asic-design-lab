#!/bin/bash
set -eu
cd "$(dirname "$0")"
R=$PWD; D=$R/results/$1; V=$R/../exp006_fa16/validator
top=$(cat "$D/top")
env/klayout30 -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/layout.gds" -rd topcell="$top" -rd schematic="$D/layout.cdl" -rd report="$D/pex.lvsdb" -rd blackbox_cells=none -rd pex="$D/pex.sp" -rd pex_res=true -rd threads=2 >"$D/pex.log" 2>&1 || true
tail -8 "$D/pex.log"
test -s "$D/pex.sp"
