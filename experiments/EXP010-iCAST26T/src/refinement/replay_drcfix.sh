#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${VALIDATOR_DIR:?set to pinned ASAP7 validator directory containing klayout314 and pdk}"
: "${SIMENV_DIR:?set to restored ngspice44.2 + ASAP7 BSIM-CMG env from EXP009}"
export LD_LIBRARY_PATH="$SIMENV_DIR/usrroot/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"
export PYTHONDONTWRITEBYTECODE=1
python - <<'PY'
import gen_yang324 as g,gen_yang270pen as h
assert g.work(18,19022,1,0,0,False,35,14.5)
assert h.work(18,23023,1,0,0,False,500,14.5)
PY
K="$VALIDATOR_DIR/klayout314"; V="$VALIDATOR_DIR"
for pair in "v18s19022o0f0p35r0m2e14.5_yang324 YANG26_FIX324" "v18s23023o0f0p500r0m2e14.5_yang270pen YANG26_FIX270"; do
 set -- $pair; p="$PWD/$1"; label="$2"
 "$K" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$p/yang26.gds" -rd topcell=YANG26_PHYS32 -rd report="$p/replay_drc.lyrdb" -rd threads=1
 "$K" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$p/yang26.gds" -rd topcell=YANG26_PHYS32 -rd schematic="$p/yang26.cdl" -rd report="$p/replay_pex.lvsdb" -rd blackbox_cells=none -rd threads=1 -rd pex="$p/replay_pex.sp" -rd pex_res=true
 python - "$p" "$label" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);label=sys.argv[2]
s=(p/'replay_pex.sp').read_text().replace('\\$','n_internal_').replace('$','n_internal_').replace('YANG26_PHYS32',label)
Path(label+'.sp').write_text(s)
PY
 python simulate_portable.py "$label" tt .7 driver 1
done
p="$PWD/v18s19022o0f0p35r0m2e14.5_yang324"
python make_tap.py "$p" 324
"$K" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$p/tap_fixed.gds" -rd topcell=YANG26_TAP_FIXED -rd report="$p/replay_tap.lyrdb" -rd threads=1
"$K" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$p/tap_fixed.gds" -rd topcell=YANG26_TAP_FIXED -rd schematic="$p/tap_fixed.cdl" -rd report="$p/replay_tap.lvsdb" -rd blackbox_cells=none -rd threads=1 -rd body=true -rd pex="$p/replay_tap.sp" -rd pex_res=true
for load in .5 2;do python simulate_portable.py YANG26_FIX324 tt .7 driver "$load";done
for c in ff ss;do python simulate_portable.py YANG26_FIX324 "$c" .7 driver 1;done
