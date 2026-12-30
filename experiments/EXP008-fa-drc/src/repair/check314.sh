#!/bin/bash
set -u
D="$PWD/$1"
V=/tmp/icast26_drc/validator
K=$V/klayout314
"$K" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/fa16_12t.gds" -rd topcell=FA16_PTL_12T_R -rd schematic="$D/fa16_12t.cdl" -rd report="$D/lvs.lvsdb" -rd blackbox_cells=none -rd target_netlist="$D/extracted.cir" -rd threads=2 >"$D/lvs.log" 2>&1 &
"$K" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$D/fa16_12t.gds" -rd topcell=FA16_PTL_12T_R -rd report="$D/drc.lyrdb" -rd threads=2 >"$D/drc.log" 2>&1 &
wait
tail -7 "$D/lvs.log"; tail -4 "$D/drc.log"
python - "$D" <<'PY'
import sys,xml.etree.ElementTree as E
for item in E.parse(sys.argv[1]+'/drc.lyrdb').findall('.//items/item'):
 print(item.findtext('category'),[v.text for v in item.findall('.//value')])
PY
