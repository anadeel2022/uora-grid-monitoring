#!/usr/bin/env bash
# Recreate every quantitative output from included traces, checking input hashes first.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum --quiet -c MANIFEST.sha256
bash check.sh
bash check_cross.sh
python3 figures.py
echo 'Calculated all tables and figures. Compare updated output with the archive as needed.'

