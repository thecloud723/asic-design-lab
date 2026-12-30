#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${VALIDATOR_DIR:?set to ASAP7 validator containing klayout314 and pdk}"
: "${SIMENV_DIR:?set to ASAP7 BSIM-CMG + ngspice44.2 env}"
export LD_LIBRARY_PATH="$SIMENV_DIR/usrroot/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"
export PYTHONDONTWRITEBYTECODE=1
python - <<'PY'
import gen_low324 as g
p=g.work(30,57065,1,4,0,False,100,14.5,[(1,2),(5,2),(12,2),(14,2),(8,2),(10,2)])
assert p
print(p)
PY
p="$PWD/v30s57065b6o0f0p100r4m2e14.5_low324"
K="$VALIDATOR_DIR/klayout314"
python make_tap_low.py "$p" 324
"$K" -b -r "$VALIDATOR_DIR/pdk/drc/asap7.lydrc" -rd input="$p/yang26.gds" -rd topcell=YANG26_PHYS32 -rd report="$p/drc.lyrdb" -rd threads=1
"$K" -b -r "$VALIDATOR_DIR/pdk/lvs/asap7.lvs" -rd input="$p/yang26.gds" -rd topcell=YANG26_PHYS32 -rd schematic="$p/yang26.cdl" -rd report="$p/pex.lvsdb" -rd blackbox_cells=none -rd threads=1 -rd pex="$p/pex.sp" -rd pex_res=true
"$K" -b -r "$VALIDATOR_DIR/pdk/drc/asap7.lydrc" -rd input="$p/tap_fixed.gds" -rd topcell=YANG26_TAP_FIXED -rd report="$p/tap.lyrdb" -rd threads=1
"$K" -b -r "$VALIDATOR_DIR/pdk/lvs/asap7.lvs" -rd input="$p/tap_fixed.gds" -rd topcell=YANG26_TAP_FIXED -rd schematic="$p/tap_fixed.cdl" -rd report="$p/tap_pex.lvsdb" -rd blackbox_cells=none -rd threads=1 -rd body=true -rd pex="$p/tap_pex.sp" -rd pex_res=true
python - <<'PY'
from pathlib import Path
p=Path('v30s57065b6o0f0p100r4m2e14.5_low324')
for a,b,l in [('pex.sp','YANG26_PHYS32','YANG26_V3_30'),('tap_pex.sp','YANG26_TAP_FIXED','YANG26_V3_TAP30')]:
 Path(l+'.sp').write_text((p/a).read_text().replace('\\$','n_internal_').replace('$','n_internal_').replace(b,l))
PY
python simulate_portable.py YANG26_V3_30 tt .7 driver 1
python simulate_portable.py YANG26_V3_TAP30 tt .7 driver 1
python audit_low.py "$p" results
python render_low.py "$p" results/9T-30site-schematic
