#!/bin/bash
set -eu
D=$(realpath "$1")
V="${ASAP7_VALIDATOR:?set ASAP7_VALIDATOR}"
K=$V/klayout314
"$K" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/isscc12t.gds" -rd topcell=ISSCC12T -rd schematic="$D/isscc12t.cdl" -rd report="$D/lvs.lvsdb" -rd blackbox_cells=none -rd target_netlist="$D/extracted.cir" -rd threads=1 >"$D/lvs.log" 2>&1 &
"$K" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$D/isscc12t.gds" -rd topcell=ISSCC12T -rd report="$D/drc.lyrdb" -rd threads=1 >"$D/drc.log" 2>&1 &
wait
tail -3 "$D/lvs.log"
python - "$D" <<'PY'
import sys,xml.etree.ElementTree as E,collections
r=E.parse(sys.argv[1]+'/drc.lyrdb');c=collections.Counter(x.text for x in r.findall('.//items/item/category'));print(sum(c.values()),c)
PY
