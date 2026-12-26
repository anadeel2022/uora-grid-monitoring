#!/usr/bin/env bash
set -euo pipefail
project=$(cd "$(dirname "$0")/.." && pwd)
checkout=${1:-"$project/ns3_checkout"}
if [[ ! -d "$checkout/.git" ]]; then
 git clone https://github.com/imec-idlab/WiFi_UORA_ns3.git "$checkout"
fi
cd "$checkout"
git checkout 26a409827af27bf18e4f9bc69d16fc30c587d850
if [[ -n "$(git status --porcelain)" ]]; then
 echo 'Use a clean checkout. Existing source changes will not be overwritten.' >&2
 exit 1
fi
python3 "$project/code/instrument.py" "$checkout"
python3 "$project/code/enhance.py" "$checkout"
python3 "$project/code/extend.py" "$checkout"
python3 "$project/code/order.py" "$checkout"
cp "$project/code/final-uora.cc" scratch/final-uora.cc
cmake -G Ninja -S . -B cmake-cache -DCMAKE_BUILD_TYPE=Release '-DCMAKE_CXX_FLAGS_RELEASE=-O1 -DNDEBUG' \
 '-DNS3_ENABLED_MODULES=wifi;applications;flow-monitor;internet;mobility' \
 -DNS3_EXAMPLES=OFF -DNS3_TESTS=OFF -DNS3_GTK3=OFF \
 -DNS3_PYTHON_BINDINGS=OFF -DCMAKE_CXX_STANDARD=17
cmake --build cmake-cache --target scratch_final-uora -j 6
printf '\nExecutable: %s/build/scratch/ns3.38-final-uora\n' "$checkout"
