#!/usr/bin/env bash
set -eu
mkdir -p replay
for s in rr backlog;do
  "$1" --out=replay/$s --seed=2810001 --arm=A --stations=32 --payload=250 --power=20 --radius=10 --scheduler=$s --timing=immediate --trace=inputs/t2810001_0.csv
  for f in packets.csv events.csv phy.csv summary.json;do
     cmp replay/${s}_$f raw/core_0_${s}_immediate_A_$f
     echo "$s $f identical"
  done
done
