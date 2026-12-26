#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c PLAN.sha256
sha256sum --quiet -c cross/PLAN.sha256
mkdir -p cross/analysis
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
g++ -O1 -std=c++17 cross/replay.cc -o "$tmp/six"
"$tmp/six"
python3 cross_stats.py

