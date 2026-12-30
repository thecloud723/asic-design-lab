#!/bin/bash
set -eu
cd "$(dirname "$0")"
for mode in simulate_24t.py simulate_buffered_24t.py; do
 for c in fa24_75t std75t fa16_fixed; do
  for l in 0.5 1 2; do echo "$mode $c tt $l"; done
 done
done | xargs -P 6 -n4 python
for mode in simulate_24t_gear.py simulate_buffered_24t_gear.py; do
 for c in fa24_6t_xact std6txact_gear fa24_75t std75t fa16_fixed; do
  echo "$mode $c tt 1"
 done
done | xargs -P 5 -n4 python
