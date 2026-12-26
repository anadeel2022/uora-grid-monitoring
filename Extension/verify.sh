#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
sha256sum --quiet --check PLAN.sha256
sha256sum --quiet --check REPLICATION.sha256
python3 regression.py
python3 analyze.py --refresh
python3 audit_radius.py
python3 check_context.py
python3 check_replication.py
python3 plots.py
echo 'All data and pairing checks passed.'
