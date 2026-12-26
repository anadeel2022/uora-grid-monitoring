#!/usr/bin/env bash
# Execute once after code/build_ns3.sh on its clean experiment checkout.
set -euo pipefail
cd "$(dirname "$0")"
dest="$(realpath "${1:-ns3_checkout}")"
cmp code/final-uora.cc "$dest/scratch/final-uora.cc"
test -d "$dest/cmake-cache"
if [[ -e "$dest/scratch/cross-uora.cc" ]]; then
 cmp cross/final-uora.cc "$dest/scratch/cross-uora.cc"
else
 cp cross/final-uora.cc "$dest/scratch/cross-uora.cc"
fi
cmake -S "$dest" -B "$dest/cmake-cache"
cmake --build "$dest/cmake-cache" --target scratch_cross-uora -j 4
printf 'Diagnostic executable %s/build/scratch/ns3.38-cross-uora\n' "$dest"

