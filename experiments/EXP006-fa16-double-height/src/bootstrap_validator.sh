#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python -m pip install --target py klayout==0.30.14
mkdir -p validator/{root,pdk/lvs,pdk/drc,pdk/tech}
cd validator
get(){ curl -fLsS --retry 3 --max-time 180 "$1" -o "$2"; }
get https://deb.debian.org/debian/pool/main/k/klayout/klayout_0.30.0-1+b1_amd64.deb klayout.deb
get https://deb.debian.org/debian/pool/main/r/ruby3.3/libruby3.3_3.3.14-0+deb13u1_amd64.deb ruby.deb
get https://deb.debian.org/debian/pool/main/q/qtxmlpatterns-opensource-src/libqt5xmlpatterns5_5.15.15-2_amd64.deb qt.deb
for f in klayout ruby qt;do dpkg-deb -x "$f.deb" root;done
base=https://raw.githubusercontent.com/laurentc2/ASAP7_for_KLayout/ef77f080381cab3993428492a3dcb41044c3f518
get "$base/drc/drc_ASAP7.lydrc" pdk/drc/asap7.lydrc
get "$base/asap7.lyp" pdk/asap7.lyp
base=https://raw.githubusercontent.com/iic-jku/IIC-OSIC-TOOLS/50f397eb4819278ac4127fbc5d689ad659401dbd/_build/images/open_pdks
get "$base/scripts/fix_asap7_drc_deck.py" fix_drc.py
get "$base/scripts/asap7_passives.py" asap7_passives.py
get "$base/asap7/libs.tech/klayout/lvs/asap7.lvs" pdk/lvs/asap7.lvs
get "$base/asap7/libs.tech/klayout/drc/asap7_passives.drc" pdk/drc/asap7_passives.drc
base=https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/ab3f839e9229a2276ae3d50084233c7431d7bd2b/flow/platforms/asap7
get "$base/rcx_patterns.rules" rcx_patterns.rules
get "$base/setRC.tcl" setRC.tcl
python - <<'PY'
import asap7_passives as a
a.write_json(a.parameters('rcx_patterns.rules'),'pdk/tech/asap7_passives.json')
PY
python fix_drc.py pdk/drc/asap7.lydrc pdk/drc/asap7_passives.drc
