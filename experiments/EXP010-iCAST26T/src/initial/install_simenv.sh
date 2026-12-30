#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
get(){ curl -fLsS --retry 2 --max-time 180 "$1" -o "$2"; }
get 'https://deb.debian.org/debian/pool/main/n/ngspice/ngspice_44.2+ds-1_amd64.deb' download/ngspice.deb &
get 'https://fides.fe.uni-lj.si/openvaf/download/openvaf-reloaded-osdi_0.4-73-g643fcea-linux_x64.tar.gz' download/openvaf.tar.gz &
git clone --filter=blob:none --no-checkout https://github.com/CedarEDA/CMC.jl.git cmc > clone.log 2>&1 &
base=https://raw.githubusercontent.com/iic-jku/IIC-OSIC-TOOLS/50f397eb4819278ac4127fbc5d689ad659401dbd/_build/images/open_pdks/scripts
get "$base/asap7_models.py" asap7_models.py &
get "$base/asap7_passives.py" asap7_passives.py &
get "$base/fix_bsimcmg107_va.py" fix_bsimcmg107_va.py &
for c in TT SS FF; do get "https://raw.githubusercontent.com/The-OpenROAD-Project/asap7_pdk_r1p7/58d72c9d291e186a77468586ab0c43d8a21eda6a/models/hspice/7nm_${c}_160803.pm" "pdk/libs.tech/hspice/7nm_${c}_160803.pm" & done
base=https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/ab3f839e9229a2276ae3d50084233c7431d7bd2b/flow/platforms/asap7
get "$base/rcx_patterns.rules" pdk/libs.tech/librelane/common/rcx_patterns.rules &
get "$base/setRC.tcl" pdk/libs.tech/librelane/common/setRC.tcl &
wait
echo "4d76721dd91416055b1088cfc58626d4db47b91afda7c73258c0968ba6e4d24e  download/ngspice.deb
1e095a789ccc06ff5f3f7e7ba3ea8ca76aa63c40482e5901fb73bc54282f8d28  download/openvaf.tar.gz" | sha256sum -c
dpkg-deb -x download/ngspice.deb usrroot
tar xzf download/openvaf.tar.gz -C openvaf
git -C cmc sparse-checkout set --no-cone /cmc_models/bsimcmg107/ /LICENSE
git -C cmc checkout 548cc7aec3fabcc6765b38eaa8ecef1b2630607a
python asap7_models.py pdk/libs.tech/hspice pdk/libs.tech
base=$PWD
(cd cmc/cmc_models/bsimcmg107; python "$base/fix_bsimcmg107_va.py" bsimcmg_body.include; "$base/openvaf/openvaf-r" --target_cpu generic bsimcmg.va -o "$base/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi")
usrroot/usr/bin/ngspice --version | head -4
echo "osdi $base/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi" > spiceinit
touch READY
