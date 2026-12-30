#!/bin/bash
# Run in archive root; reuse original EXP008 and EXP009 dependencies (not distributed as binaries).
# KLayout0.30.14 executable wrapper in $K, pdk path with drc/asap7.lydrc and lvs/asap7.lvs in $V/pdk.
# Copy EXP009 post/env to post/env or link it, with ngspice44.2 and ASAP7 model+OpenVAF OSDI installed.
set -euo pipefail
: "${K:?Set K to absolute KLayout 0.30.14 wrapper}"
: "${V:?Set V to ASAP7 validator directory}"
export PYTHONPATH="${PYTHONPATH:-}"
python repair_b.py fix02
python fixture_and_xor.py
D="$PWD/fix02"
"${K}" -b -r "${V}/pdk/drc/asap7.lydrc" -rd input="$D/fa16_12t.gds" -rd topcell=FA16_PTL_12T_R -rd report="$D/drc.lyrdb" -rd threads=2 >"$D/drc.log" 2>&1
"${K}" -b -r "${V}/pdk/drc/asap7.lydrc" -rd input="$D/tap_fixed.gds" -rd topcell=FA16_TAP_FIXED -rd report="$D/tap_fixed.lyrdb" -rd threads=2 >"$D/tap_drc.log" 2>&1
"${K}" -b -r "${V}/pdk/lvs/asap7.lvs" -rd input="$D/fa16_12t.gds" -rd topcell=FA16_PTL_12T_R -rd schematic="$D/fa16_12t.cdl" -rd report="$D/pex.lvsdb" -rd blackbox_cells=none -rd pex="$D/pex.sp" -rd pex_res=true -rd threads=2 >"$D/pex.log" 2>&1
"${K}" -b -r "${V}/pdk/lvs/asap7.lvs" -rd input="$D/tap_fixed.gds" -rd topcell=FA16_TAP_FIXED -rd schematic="$D/tap_fixed.cdl" -rd report="$D/tap_fixed.lvsdb" -rd body=true -rd blackbox_cells=none -rd pex="$D/tap_pex.sp" -rd pex_res=true -rd threads=2 >"$D/tap_lvs_pex.log" 2>&1
cp fix02/pex.sp post/results/fix02/pex.sp
cp fix02/tap_pex.sp post/results/tap_fix02/pex.sp
cd post
printf 'osdi %s\n' "$PWD/env/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi" > sim/.spiceinit
for load in 0.5 1 2; do python simulate_buffered.py fix02 tt "$load"; done
python simulate_buffered.py tap_fix02 tt 1
for c in ff ss; do python simulate_buffered.py fix02 "$c" 1; done
cd ..
python plot_old16t.py
