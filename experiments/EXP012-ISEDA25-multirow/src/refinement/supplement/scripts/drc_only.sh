#!/bin/bash
set -e
V="${ASAP7_VALIDATOR:?set ASAP7_VALIDATOR}";D=$PWD/$1
"$V/klayout314" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$D/fa16_12t.gds" -rd topcell=FA16_PTL_12T_R -rd report="$D/drc.lyrdb" -rd threads=1 >"$D/drc.log" 2>&1
python - "$D" <<'PY'
import sys,xml.etree.ElementTree as E,collections,pathlib
d=pathlib.Path(sys.argv[1]);r=E.parse(d/'drc.lyrdb');c=collections.Counter(x.text.strip("'") for x in r.findall('.//items/item/category'));print(d.name,sum(c.values()),c,flush=True)
PY
