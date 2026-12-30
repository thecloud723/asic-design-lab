#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p download usrroot klayout-new openvaf pdk/libs.tech/{hspice,ngspice/osdi,librelane/common} ../sim
f(){ curl -fLsS --retry 2 --max-time 180 "$1" -o "download/$2"; }
f 'https://deb.debian.org/debian/pool/main/n/ngspice/ngspice_44.2+ds-1_amd64.deb' ngspice.deb &
f 'https://klayout.org/downloads/Ubuntu-24/klayout_0.30.14-1_amd64.deb' klayout_new.deb &
f 'https://archive.ubuntu.com/ubuntu/pool/main/r/ruby3.2/libruby3.2_3.2.3-1ubuntu0.24.04.9_amd64.deb' ruby32.deb &
f 'https://archive.ubuntu.com/ubuntu/pool/main/libg/libgit2/libgit2-1.7_1.7.2+ds-1ubuntu3.3_amd64.deb' git2.deb &
f 'https://fides.fe.uni-lj.si/openvaf/download/openvaf-reloaded-osdi_0.4-73-g643fcea-linux_x64.tar.gz' openvaf.tar.gz &
wait
cp ../../layout/validator/qt.deb download/
cat > checksums <<'HASH'
f3efef28fa7d8c0bd0b92cc4ab1a7e504de9f0bf382c2a5596f6cb9f84267da4  git2.deb
7a9ce3a5001894dc6a4bd61057b7cf8f95e76152e0e754d2c4cf7fa8bcc4ddf0  klayout_new.deb
4d76721dd91416055b1088cfc58626d4db47b91afda7c73258c0968ba6e4d24e  ngspice.deb
89a0e49b9a5c7fbe010e7e987930e215d43c7ac3b34871325d178441ff6b5ccd  qt.deb
d78acc7e277aa74b5eb44851e02c7812ba254ab25c44840e6b8a06ae84d1d950  ruby32.deb
1e095a789ccc06ff5f3f7e7ba3ea8ca76aa63c40482e5901fb73bc54282f8d28  openvaf.tar.gz
HASH
(cd download; sha256sum -c ../checksums)
for f in ngspice qt; do dpkg-deb -x download/$f.deb usrroot; done
for f in klayout_new ruby32 git2; do dpkg-deb -x download/$f.deb klayout-new; done
tar xzf download/openvaf.tar.gz -C openvaf
git clone --filter=blob:none --no-checkout https://github.com/CedarEDA/CMC.jl.git cmc && git -C cmc sparse-checkout set --no-cone /cmc_models/bsimcmg107/ /LICENSE && git -C cmc checkout 548cc7aec3fabcc6765b38eaa8ecef1b2630607a
base=https://raw.githubusercontent.com/iic-jku/IIC-OSIC-TOOLS/50f397eb4819278ac4127fbc5d689ad659401dbd/_build/images/open_pdks/scripts
for script in fix_bsimcmg107_va.py asap7_models.py; do curl -fLsS "$base/$script" -o "$script"; done
cp ../../layout/validator/asap7_passives.py .
cp ../../layout/validator/{rcx_patterns.rules,setRC.tcl} pdk/libs.tech/librelane/common/
for c in TT SS FF; do curl -fLsS "https://raw.githubusercontent.com/The-OpenROAD-Project/asap7_pdk_r1p7/58d72c9d291e186a77468586ab0c43d8a21eda6a/models/hspice/7nm_${c}_160803.pm" -o pdk/libs.tech/hspice/7nm_${c}_160803.pm & done
wait
python asap7_models.py pdk/libs.tech/hspice pdk/libs.tech
base=$PWD; (cd cmc/cmc_models/bsimcmg107; python "$base/fix_bsimcmg107_va.py" bsimcmg_body.include; "$base/openvaf/openvaf-r" --target_cpu generic bsimcmg.va -o "$base/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi")
printf 'osdi %s\n' "$base/pdk/libs.tech/ngspice/osdi/bsimcmg.osdi" > ../sim/.spiceinit
