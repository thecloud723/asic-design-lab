#!/bin/bash
set -eu
V=$PWD/validator;D=$PWD/$1
export LD_LIBRARY_PATH=$V/root/usr/lib/klayout:$V/root/usr/lib/x86_64-linux-gnu; export QT_QPA_PLATFORM=offscreen; export RUBYLIB=$V/root/usr/lib/ruby/3.3.0:$V/root/usr/lib/x86_64-linux-gnu/ruby/3.3.0; export GEM_HOME=$V/root/usr/lib/ruby/gems/3.3.0
K=$V/root/usr/lib/klayout/klayout
"$K" -b -r "$V/pdk/drc/asap7.lydrc" -rd input="$D/tap_context.gds" -rd topcell=FA16_TAP_CONTEXT -rd report="$D/tap_context.lyrdb" -rd threads=2 >"$D/tap_context.log" 2>&1
python - "$D" <<'PY'
import sys,xml.etree.ElementTree as E,collections
r=E.parse(sys.argv[1]+'/tap_context.lyrdb');c=collections.Counter(x.text for x in r.findall('.//items/item/category'));print(sum(c.values()),c)
PY
