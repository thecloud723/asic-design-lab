#!/bin/bash
set -eu
V=${ASAP7_VALIDATOR:?set ASAP7_VALIDATOR to restored public KLayout 0.30.14 validator env}
D=$(realpath "${1:-selected}")
P=$(python -c 'import sys;from pathlib import Path;print(Path(sys.executable).parent.parent)')
export LD_LIBRARY_PATH=$V/root/usr/lib/klayout:$V/root/usr/lib/x86_64-linux-gnu:$P/lib
export QT_QPA_PLATFORM=offscreen PYTHONHOME=$P
export RUBYLIB=$V/root/usr/lib/ruby/3.2.0:$V/root/usr/lib/x86_64-linux-gnu/ruby/3.2.0
export GEM_HOME=$V/root/usr/lib/ruby/gems/3.2.0
K=$V/root/usr/bin/klayout
"$K" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$D/isscc12t.gds" -rd topcell=ISSCC12T -rd report="$D/drc.lyrdb" -rd threads=1
"$K" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$D/tap_fixed.gds" -rd topcell=ISSCC12T_TAP_FIXED -rd report="$D/tap_fixed.lyrdb" -rd threads=1
"$K" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/isscc12t.gds" -rd topcell=ISSCC12T -rd schematic="$D/isscc12t.cdl" -rd report="$D/pex.lvsdb" -rd blackbox_cells=none -rd pex="$D/pex.sp" -rd pex_res=true -rd threads=1
"$K" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/tap_fixed.gds" -rd topcell=ISSCC12T_TAP_FIXED -rd schematic="$D/tap_fixed.cdl" -rd report="$D/tap_pex.lvsdb" -rd blackbox_cells=none -rd pex="$D/tap_rc.sp" -rd pex_res=true -rd body=true -rd threads=1
