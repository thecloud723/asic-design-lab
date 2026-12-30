#!/bin/bash
set -u
V=$PWD/validator; D=$PWD/$1
export LD_LIBRARY_PATH=$V/root/usr/lib/klayout:$V/root/usr/lib/x86_64-linux-gnu; export QT_QPA_PLATFORM=offscreen; export RUBYLIB=$V/root/usr/lib/ruby/3.3.0:$V/root/usr/lib/x86_64-linux-gnu/ruby/3.3.0; export GEM_HOME=$V/root/usr/lib/ruby/gems/3.3.0
K=$V/root/usr/lib/klayout/klayout
"$K" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/fa16_12t.gds" -rd topcell=FA16_RAMESH_2026 -rd schematic="$D/fa16_12t.cdl" -rd report="$D/lvs.lvsdb" -rd blackbox_cells=none -rd target_netlist="$D/extracted.cir" -rd threads=2 >"$D/lvs.log" 2>&1 &
"$K" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$D/fa16_12t.gds" -rd topcell=FA16_RAMESH_2026 -rd report="$D/drc.lyrdb" -rd threads=2 >"$D/drc.log" 2>&1 &
wait; tail -12 "$D/lvs.log"; tail -4 "$D/drc.log"
python - "$D" <<'PY'
import sys,xml.etree.ElementTree as E,collections
r=E.parse(sys.argv[1]+'/drc.lyrdb');c=collections.Counter(x.text for x in r.findall('.//items/item/category'));print(sum(c.values()),c)
PY
