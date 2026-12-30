#!/bin/bash
set -eu
cd "$(dirname "$0")"
V="${ASAP7_VALIDATOR:?set ASAP7_VALIDATOR}"
POST="${EXP009_POST:?set EXP009_POST}"
mkdir -p results sim logs
ln -sfn "$POST/env" env
ln -sfn "$POST/results/6t_INV" results/6t_INV
cp "$POST/simulate_buffered_24t.py" ./simulate_buffered_24t.py
cp "$POST/simulate_24t.py" ./simulate_24t.py
for d in "$@"; do
   D="$PWD/$d"; mkdir -p "results/$d"
   "$V/klayout314" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/fa16_12t.gds" -rd topcell=FA16_PTL_12T_R -rd schematic="$D/fa16_12t.cdl" -rd report="$D/pex_rc.lvsdb" -rd blackbox_cells=none -rd pex="$D/pex_rc.sp" -rd pex_res=true -rd threads=1 > "$D/pex_rc.log" 2>&1 || { tail -12 "$D/pex_rc.log";continue; }
   tail -10 "$D/pex_rc.log"
   cp "$D/pex_rc.sp" "results/$d/pex.sp"
   export LD_LIBRARY_PATH="$POST/env/usrroot/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"
   export SPICE_LIB_DIR="$POST/env/usrroot/usr/share/ngspice"
   python simulate_buffered_24t.py "$d" tt 1 || true
   unset LD_LIBRARY_PATH
done
