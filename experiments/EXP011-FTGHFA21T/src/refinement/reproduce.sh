#!/bin/bash
# Reproduction from saved exact GDS/PEX; requires public model environment (EXP007/009)
set -euo pipefail
cd "$(dirname "$0")"
: "${ASAP7_VALIDATOR:?directory with klayout314 wrapper/pdk/lvs/asap7.lvs, see EXP009 restore_rc.sh}"
: "${FA_SPICE_ENV:?EXP009 post/env, including ngspice44.2 and ASAP7 OSDI models}"
export PYTHONPATH="${KLAYOUT_PY:?KLayout 0.30.14 Python module directory}${PYTHONPATH:+:$PYTHONPATH}"
mkdir -p post/{sim,logs}
ln -sfn "$FA_SPICE_ENV" post/env
printf 'osdi %s\n' "$FA_SPICE_ENV/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi" > post/sim/.spiceinit
D="$(realpath measured)"
"$ASAP7_VALIDATOR/klayout314" -b -r "$ASAP7_VALIDATOR/pdk/lvs/asap7.lvs" -rd input="$D/ftghfa.gds" -rd topcell=FTGHFA21_00 -rd schematic="$D/ftghfa.cdl" -rd report="$D/pex.replay.lvsdb" -rd blackbox_cells=none -rd pex="$D/pex.replay.sp" -rd pex_res=true -rd threads=1
"$ASAP7_VALIDATOR/klayout314" -b -r "$ASAP7_VALIDATOR/pdk/drc/asap7.lydrc" -rd input="$D/ftghfa.gds" -rd topcell=FTGHFA21_00 -rd report="$D/drc.replay.lyrdb" -rd threads=1 > "$D/drc.replay.log" 2>&1
cp "$D/pex.replay.sp" post/results/ftghfa21/pex.sp
for label in ftghfa21 fa24_75t std75t fa16_fixed;do
 python post/simulate_buffered_24t.py "$label" tt 1
done
python plot_measured.py
