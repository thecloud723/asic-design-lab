#!/usr/bin/env bash
# Prepare portable cell-PEX test workspace. Original measurements are untouched.
set -euo pipefail
E=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$E/../.." && pwd)
W="${EXP009_WORK:-$E/.run}"
mkdir -p "$W"
if [[ ! -f "$W/.unpacked" ]]; then
  tar -xzf "$E/EXP009-Ramesh16T-DRC0-artifacts.tar.gz" -C "$W"
  touch "$W/.unpacked"
fi
# Editable source overlays the archive snapshot.
cp -r "$E/src/layout/." "$W/layout/"
cp -r "$E/src/post/." "$W/post/"
mkdir -p "$W/post/"{env,sim,logs}
if [[ "${1:-prepare}" == check ]]; then
  cd "$W/layout"
  [[ -x validator/root/usr/lib/klayout/klayout ]] || bash bootstrap_validator.sh
  bash check.sh "${2:-v10s1303001o0f0p40r0m2e14.5_fixed}"
  bash tap_fixed_check.sh "${2:-v10s1303001o0f0p40r0m2e14.5_fixed}"
  exit
fi
if [[ ! -x "$W/post/env/usrroot/usr/bin/ngspice" || ! -s "$W/post/env/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi" ]]; then
  cp "$ROOT/setup/bootstrap_spice.sh" "$W/post/env/setup_spice_only.sh"
  cp "$ROOT/setup/spice-dependencies.sha256" "$W/post/env/checksums"
  bash "$W/post/env/setup_spice_only.sh"
fi
printf 'osdi %s\n' "$(realpath "$W/post/env/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi")" > "$W/post/sim/.spiceinit"
if [[ "${1:-prepare}" == simulate ]]; then
  cd "$W/post"
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python simulate_buffered.py "${2:-fa16_fixed}" "${3:-tt}" "${4:-1}"
else
  printf '%s\n' "EXP009_POST=$W/post"
fi
