#!/bin/bash
set -eu
V=$PWD/validator;D=$PWD/$1
export LD_LIBRARY_PATH=$V/root/usr/lib/klayout:$V/root/usr/lib/x86_64-linux-gnu
export QT_QPA_PLATFORM=offscreen
export RUBYLIB=$V/root/usr/lib/ruby/3.3.0:$V/root/usr/lib/x86_64-linux-gnu/ruby/3.3.0
export GEM_HOME=$V/root/usr/lib/ruby/gems/3.3.0
K=$V/root/usr/lib/klayout/klayout
"$K" -b -r "$V/pdk/lvs/asap7.lvs" -rd input="$D/${2:-fa16_12t.gds}" -rd topcell="${3:-FA16_PTL_12T_R}" -rd schematic="$D/${4:-fa16_12t.cdl}" -rd report="$D/pex.lvsdb" -rd blackbox_cells=none -rd pex="$D/pex.sp" -rd pex_res=false -rd threads=2 >"$D/pex.log" 2>&1
tail -12 "$D/pex.log"
