#!/bin/bash
set -eu
V="${ASAP7_VALIDATOR:?set ASAP7_VALIDATOR}";D=$PWD/$1
"$V/klayout314" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/fa16_12t.gds" -rd topcell=FA16_PTL_12T_R -rd schematic="$D/fa16_12t.cdl" -rd report="$D/lvs.lvsdb" -rd blackbox_cells=none -rd target_netlist="$D/extracted.cir" -rd threads=1 >"$D/lvs.log" 2>&1 
"$V/klayout314" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$D/fa16_12t.gds" -rd topcell=FA16_PTL_12T_R -rd report="$D/drc.lyrdb" -rd threads=1 >"$D/drc.log" 2>&1
python - "$D" <<'PY'
import sys,xml.etree.ElementTree as E,collections,pathlib
d=pathlib.Path(sys.argv[1]);r=E.parse(d/'drc.lyrdb');c=collections.Counter(x.text.strip("'") for x in r.findall('.//items/item/category'))
l='netlists match' in (d/'lvs.log').read_text();print(d.name,sum(c.values()),l,c,flush=True)
PY
