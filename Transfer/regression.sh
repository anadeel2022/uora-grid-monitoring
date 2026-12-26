#!/usr/bin/env bash
# Optional. Compare two legacy-mode runs with the previous release.
set -euo pipefail
exe="$(realpath "$1")"
cd "$(dirname "$0")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
for r in rr backlog;do
 "$exe" --seed=2910001 --trace=reference/legacy.csv --out="$tmp/$r" --arm=A --timing=immediate --scheduler="$r" --stations=32 --payload=250 --radius=10 --power=20 --mixedBytes=1 --rings=1 --scenarioIndex=0
 for k in events.csv packets.csv phy.csv summary.json;do
   cmp "$tmp/${r}_${k}" "reference/${r}_${k}"
 done
done
echo "Legacy RR and backlog replays match in all eight files."
