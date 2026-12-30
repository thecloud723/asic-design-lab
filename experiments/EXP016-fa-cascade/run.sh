#!/usr/bin/env bash
set -euo pipefail
E=$(cd "$(dirname "$0")" && pwd); F=$(cd "$E/../EXP009-Ramesh16T-DRC0" && pwd)
W="${EXP016_WORK:-$E/.run}"
if [[ -z "${EXP009_POST:-}" ]]; then
  bash "$F/run.sh" prepare
  export EXP009_POST="${EXP009_WORK:-$F/.run}/post"
fi
test -x "$EXP009_POST/env/usrroot/usr/bin/ngspice"
mkdir -p "$W"
if [[ ! -f "$W/.unpacked" ]]; then
  tar -xzf "$E/EXP016-cell-PEX-cascade-artifacts.tar.gz" -C "$W"
  touch "$W/.unpacked"
fi
cp "$E/src/"*.py "$W/"
cd "$W"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR="$W/mplcache"
case "${1:-micro}" in
 micro)
   for mode in ${2:-R16 I24 P28}; do python micro_cascade.py "$mode" tt 1 0.5; done ;;
 csa)
   for mode in ${2:-R16 I24 P28}; do QUICK=1 PERIOD_PS=400 MAX_STEP_PS=0.5 RANDOM_VECTORS=0 RUN_SUFFIX=_robust python cascade.py "$mode" tt 1; done ;;
 plot)
   python plot_micro.py
   python plot_results.py ;;
 *) echo "Usage: bash run.sh [micro|csa|plot] [R16|I24|P28]"; exit 2 ;;
esac
