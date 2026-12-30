#!/bin/bash
set -eu
V=${ASAP7_VALIDATOR:?set ASAP7_VALIDATOR to validator env}; P=$(python -c 'import sys;from pathlib import Path;print(Path(sys.executable).parent.parent)')
export LD_LIBRARY_PATH=$V/root/usr/lib/klayout:$V/root/usr/lib/x86_64-linux-gnu:$P/lib
export QT_QPA_PLATFORM=offscreen PYTHONHOME=$P
export RUBYLIB=$V/root/usr/lib/ruby/3.2.0:$V/root/usr/lib/x86_64-linux-gnu/ruby/3.2.0
export GEM_HOME=$V/root/usr/lib/ruby/gems/3.2.0
K=$V/root/usr/bin/klayout
D=$(realpath "$1")
"$K" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/isscc12t.gds" -rd topcell=ISSCC12T -rd schematic="$D/isscc12t.cdl" -rd report="$D/lvs.lvsdb" -rd blackbox_cells=none -rd target_netlist="$D/extracted.cir" -rd threads=1 >"$D/lvs.log" 2>&1
"$K" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$D/isscc12t.gds" -rd topcell=ISSCC12T -rd report="$D/drc.lyrdb" -rd threads=1 >"$D/drc.log" 2>&1
python - "$D" <<'PY'
import sys,xml.etree.ElementTree as E,collections
from pathlib import Path
D=Path(sys.argv[1]);r=E.parse(D/'drc.lyrdb');c=collections.Counter(x.text for x in r.findall('.//items/item/category'));print(D.name,sum(c.values()),dict(c),(D/'lvs.log').read_text().splitlines()[-2:])
PY
