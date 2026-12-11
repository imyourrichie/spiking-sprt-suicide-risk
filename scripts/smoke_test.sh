#!/bin/bash
# Smoke test: the whole pipeline end to end on made-up data, in a few minutes on a CPU. No dataset is needed.
#
#   scripts/smoke_test.sh               # everything goes to smoke_out/ (git-ignored)
#   scripts/smoke_test.sh /tmp/smoke    # or to another folder
#
# Steps:
#   1. scripts/make_synthetic_data.py: 160 made-up users in the KDD 2023 file format (random words; posts labelled at
#      risk also contain risk words), with the real file's quirks (two timestamp formats, duplicate rows).
#   2. scripts/prepare_kdd.py: the same cleaning and fixed splits as for the real data -> <out>/data_kdd2023/.
#   3. scripts/run_all.sh with SNN_SMOKE=1: the SNN, the non-spiking twin (A1), the time-aware leak (A8) and the
#      baselines B1, B2 (both versions) and B3, each on a subset (16 users per label, 12 posts), with a tiny random
#      encoder (hf-internal-testing/tiny-random-RobertaModel, downloaded once, < 1 MB), 3 epochs, fold 0, seed 0.
#      The built-in model checks run as in a full run.
#   4. scripts/build_report.py: <out>/report_smoke.md and the figures in <out>/figures_smoke/.
# The numbers mean nothing; the test checks that every step runs. Any error stops it with a non-zero exit code.
#
# Environment: PYTHON=<path> (default python3) must have the packages in requirements.txt; KERNEL=<name> is the
# Jupyter kernel to execute the notebooks with (default python3, the kernel of that Python).
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}
OUT=${1:-smoke_out}
mkdir -p "$OUT/raw"
OUT=$(cd "$OUT" && pwd)
START=$(date +%s)

"$PY" scripts/make_synthetic_data.py "$OUT/raw/synthetic_kdd2023.json"
"$PY" scripts/prepare_kdd.py "$OUT/raw/synthetic_kdd2023.json" "$OUT/data_kdd2023/"
SNN_SMOKE=1 SNN_ROOT="$OUT" SNN_OUT="$OUT" PYTHON="$PY" ONLY="${ONLY:-snn A1 A8 B1 B2_oblivious B2_default B3}" \
  scripts/run_all.sh kdd2023

test -s "$OUT/report_smoke.md"
echo "smoke test passed in $(( $(date +%s) - START )) s: report $OUT/report_smoke.md, figures $OUT/figures_smoke/"
