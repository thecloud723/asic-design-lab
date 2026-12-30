#!/bin/bash
set -euo pipefail
# Usage: bash replay_glitch.sh /path/to/EXP020-artifacts.tar.gz /path/to/restored/SPICE_ENV /path/to/workdir
A=$(realpath "$1"); E=$(realpath "$2"); W=$(realpath -m "$3"); D=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$W"; cd "$W"
tar xzf "$A"
mkdir -p sim logs results/{low9,6t_INV}
cp layout/site9/pex.sp results/low9/pex.sp
cp src/driver_6t_INV.pex.sp results/6t_INV/pex.sp
ln -s "$E" env
printf 'osdi %s\n' "$E/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi" > sim/.spiceinit
cp "$D"/{simulate_glitch,sweep,ci_delay_check,pvt_check,dynamic_check,plot}.py .
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python simulate_glitch.py low9 tt 1
python sweep.py
python ci_delay_check.py
python pvt_check.py
python dynamic_check.py
python plot.py
