#!/bin/bash
set -eu
V=$PWD/validator;D=$PWD/$1
export LD_LIBRARY_PATH=$V/root/usr/lib/klayout:$V/root/usr/lib/x86_64-linux-gnu; export QT_QPA_PLATFORM=offscreen; export RUBYLIB=$V/root/usr/lib/ruby/3.3.0:$V/root/usr/lib/x86_64-linux-gnu/ruby/3.3.0; export GEM_HOME=$V/root/usr/lib/ruby/gems/3.3.0
K=$V/root/usr/lib/klayout/klayout
"$K" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$D/tap_spaced.gds" -rd topcell=FA16_TAP_SPACED -rd report="$D/tap_spaced.lyrdb" -rd threads=2 >"$D/tap_spaced.log" 2>&1
python - "$D" <<'PY'
import sys,xml.etree.ElementTree as E,collections
r=E.parse(sys.argv[1]+'/tap_spaced.lyrdb');c=collections.Counter(x.text for x in r.findall('.//items/item/category'));print(sum(c.values()),c)
PY
