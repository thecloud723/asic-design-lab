#!/bin/bash
# Unpack archive; install pinned tools following parent EXP008/EXP009 README.
set -euo pipefail
cd "$(dirname "$0")"
: "${ASAP7_VALIDATOR:?Set directory containing pdk and klayout314}"
: "${PYTHONPATH:?Set KLayout Python 0.30.14 directory}"
: "${ASAP7_SPICE_ENV:?Set ngspice44.2+ASAP7 OSDI env}"
python - <<'PY'
from lowrouter_improved import route
r,f=route(10,510685,N=1,sp=6,ypitch=18,xpitch=9,viasp=23,soft=40)
assert r is not None,(r,f)
print(r)
PY
python patch4.py 4
python patch2geo.py 3
python fill_jog.py 311.0
python clip_boundary.py
lab=low10s510685x9y18sp6v23p40_p4_4_geo3_fill311.0_clip
bash check_low_portable.sh "$lab"
bash pex_low_portable.sh "$lab"
python collapse_zero.py "$lab/pex.sp" "post/results/${lab}_zeroexact/pex.sp"
python collapse_zero.py "$lab/tap_pex.sp" "post/results/tap_${lab}_zeroexact/pex.sp"
mkdir -p post/sim post/logs
ln -sfn "$ASAP7_SPICE_ENV" post/env
printf 'osdi %s\n' "$PWD/post/env/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi" > post/sim/.spiceinit
cd post
export LD_LIBRARY_PATH="$PWD/env/usrroot/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"
for load in 0.5 1 2;do python simulate_buffered.py "${lab}_zeroexact" tt "$load";done
for corner in ff ss; do python simulate_buffered.py "${lab}_zeroexact" "$corner" 1;done
python simulate_buffered.py "tap_${lab}_zeroexact" tt 1
