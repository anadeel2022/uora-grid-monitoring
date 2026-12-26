#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c PLAN.sha256
mkdir -p analysis
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
g++ -O1 -std=c++17 check_bandits.cc -o "$tmp/bandits"
"$tmp/bandits"
python3 measure.py
python3 stats.py
python3 supplement.py
