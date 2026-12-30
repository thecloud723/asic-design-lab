#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p cache tools/openroad tools/yosys tools/iverilog platforms/asap7/lib/NLDM platforms/asap7/lef
get() { mkdir -p "$(dirname "$2")"; [[ -s "$2" ]] || { curl -fLsS --retry 3 --max-time 180 "$1" -o "$2.tmp" && mv "$2.tmp" "$2"; }; }
export -f get
rev=ab3f839e9229a2276ae3d50084233c7431d7bd2b
pdk=https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/$rev/flow/platforms/asap7
while read -r sha path; do
  [[ "$path" = platforms/* ]] && get "$pdk/${path#platforms/asap7/}" "$path" &
done < dependencies.sha256
get https://deb.debian.org/debian/pool/main/y/yosys/yosys_0.52-2_amd64.deb cache/yosys.deb &
get https://deb.debian.org/debian/pool/main/y/yosys/yosys-abc_0.52-2_amd64.deb cache/yosys-abc.deb &
get https://github.com/The-OpenROAD-Project/OpenROAD/releases/download/26Q4-4893-gc5dfe53e3a/openroad-26Q4-4893-gc5dfe53e3a-linux-x86_64.tar.gz cache/openroad-26Q4-4893-gc5dfe53e3a-linux-x86_64.tar.gz &
get https://deb.debian.org/debian/pool/main/i/iverilog/iverilog_12.0-2+b1_amd64.deb cache/iverilog.deb &
wait
sha256sum -c dependencies.sha256
tar -xzf cache/openroad-26Q4-4893-gc5dfe53e3a-linux-x86_64.tar.gz --strip-components=1 -C tools/openroad
dpkg-deb -x cache/yosys.deb tools/yosys
dpkg-deb -x cache/yosys-abc.deb tools/yosys
dpkg-deb -x cache/iverilog.deb tools/iverilog
for z in platforms/asap7/lib/NLDM/*.gz; do gzip -dc "$z" > "${z%.gz}"; done
