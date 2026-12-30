#!/usr/bin/env bash
# Reproduce the tested Debian 13 x86_64 user-space environment, without Docker/root.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p cache tools/openroad tools/yosys tools/python platforms/asap7
OR=26Q4-4893-gc5dfe53e3a
ORPKG="openroad-$OR-linux-x86_64.tar.gz"
ORURL="https://github.com/The-OpenROAD-Project/OpenROAD/releases/download/$OR"
DEB="https://deb.debian.org/debian/pool/main/y/yosys"
PDK_REV=ab3f839e9229a2276ae3d50084233c7431d7bd2b
PDK_URL="https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/$PDK_REV/flow/platforms/asap7"
get() {
  local url="$1" out="$2"
  mkdir -p "$(dirname "$out")"
  if [[ ! -s "$out" ]]; then
    curl --fail --location --retry 5 --retry-all-errors --max-time 300 "$url" -o "$out.partial"
    mv "$out.partial" "$out"
  fi
}
get "$ORURL/SHA256SUMS" cache/SHA256SUMS
get "$ORURL/$ORPKG" "cache/$ORPKG"
(cd cache && grep " $ORPKG\|\*$ORPKG" SHA256SUMS | sha256sum --check)
get "$DEB/yosys_0.52-2_amd64.deb" cache/yosys.deb
get "$DEB/yosys-abc_0.52-2_amd64.deb" cache/yosys-abc.deb
while read -r checksum path; do
  if [[ "$path" == platforms/asap7/* ]]; then
    get "$PDK_URL/${path#platforms/asap7/}" "$path"
  fi
done < setup/dependencies.sha256
sha256sum --check setup/dependencies.sha256
tar -xzf "cache/$ORPKG" --strip-components=1 -C tools/openroad
dpkg-deb -x cache/yosys.deb tools/yosys
dpkg-deb -x cache/yosys-abc.deb tools/yosys
python -m pip install --target tools/python --disable-pip-version-check klayout==0.30.14 numpy==2.3.5
tools/openroad/bin/openroad -version
tools/yosys/usr/bin/yosys -V
