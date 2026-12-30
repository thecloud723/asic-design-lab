#!/bin/bash
set -u
V="${ASAP7_VALIDATOR:?set ASAP7_VALIDATOR}"; D="$(realpath "$1")"
export LD_LIBRARY_PATH=$V/root/usr/lib/klayout:$V/root/usr/lib/x86_64-linux-gnu; export QT_QPA_PLATFORM=offscreen; export RUBYLIB=$V/root/usr/lib/ruby/3.3.0:$V/root/usr/lib/x86_64-linux-gnu/ruby/3.3.0; export GEM_HOME=$V/root/usr/lib/ruby/gems/3.3.0
K=$V/root/usr/lib/klayout/klayout
"$K" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/ftghfa.gds" -rd topcell=FTGHFA21_00 -rd schematic="$D/ftghfa.cdl" -rd report="$D/lvs.lvsdb" -rd blackbox_cells=none -rd target_netlist="$D/extracted.cir" -rd threads=1 >"$D/lvs.log" 2>&1
"$K" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$D/ftghfa.gds" -rd topcell=FTGHFA21_00 -rd report="$D/drc.lyrdb" -rd threads=1 >"$D/drc.log" 2>&1
python - "$D" <<'PY'
import sys,xml.etree.ElementTree as E,collections,pathlib,json
p=pathlib.Path(sys.argv[1]);lvs='Netlists match' in (p/'lvs.log').read_text()
try:
 r=E.parse(p/'drc.lyrdb');c=collections.Counter(x.text for x in r.findall('.//items/item/category'));n=sum(c.values())
except Exception:c={};n=None
m=json.load(open(p/'metrics.json'))
o=dict(path=p.name,sites=m['sites'],area_um2=m['area_um2'],DRC=n,categories=c,LVS=lvs)
(p/'validation.json').write_text(json.dumps(o,indent=2))
print(json.dumps(o),flush=True)
PY
