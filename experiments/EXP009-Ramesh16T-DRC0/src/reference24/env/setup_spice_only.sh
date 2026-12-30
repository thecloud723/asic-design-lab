#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p download usrroot openvaf pdk/libs.tech/{hspice,ngspice/osdi}
get(){ curl -fLsS --retry 2 --max-time 150 "$1" -o "$2"; }
get 'https://deb.debian.org/debian/pool/main/n/ngspice/ngspice_44.2+ds-1_amd64.deb' download/ngspice.deb &
get 'https://fides.fe.uni-lj.si/openvaf/download/openvaf-reloaded-osdi_0.4-73-g643fcea-linux_x64.tar.gz' download/openvaf.tar.gz &
get 'https://codeload.github.com/CedarEDA/CMC.jl/tar.gz/548cc7aec3fabcc6765b38eaa8ecef1b2630607a' download/cmc.tar.gz &
base=https://raw.githubusercontent.com/iic-jku/IIC-OSIC-TOOLS/50f397eb4819278ac4127fbc5d689ad659401dbd/_build/images/open_pdks/scripts
for s in fix_bsimcmg107_va.py asap7_models.py asap7_passives.py; do get "$base/$s" "$s" & done
for c in TT FF SS; do get "https://raw.githubusercontent.com/The-OpenROAD-Project/asap7_pdk_r1p7/58d72c9d291e186a77468586ab0c43d8a21eda6a/models/hspice/7nm_${c}_160803.pm" "pdk/libs.tech/hspice/7nm_${c}_160803.pm" & done
wait
(cd download; sha256sum -c ../checksums)
dpkg-deb -x download/ngspice.deb usrroot
tar xzf download/openvaf.tar.gz -C openvaf
mkdir -p cmc; tar xzf download/cmc.tar.gz -C cmc --strip-components=1
mkdir -p pdk/libs.tech/librelane/common
rcbase=https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/ab3f839e9229a2276ae3d50084233c7431d7bd2b/flow/platforms/asap7
get "$rcbase/rcx_patterns.rules" pdk/libs.tech/librelane/common/rcx_patterns.rules
get "$rcbase/setRC.tcl" pdk/libs.tech/librelane/common/setRC.tcl
python asap7_models.py pdk/libs.tech/hspice pdk/libs.tech
base=$PWD; (cd cmc/cmc_models/bsimcmg107; python "$base/fix_bsimcmg107_va.py" bsimcmg_body.include; "$base/openvaf/openvaf-r" --target_cpu generic bsimcmg.va -o "$base/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi")
printf 'osdi %s\n' "$base/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi" > ../sim/.spiceinit
usrroot/usr/bin/ngspice --version | head -6
