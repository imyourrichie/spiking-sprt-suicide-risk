#!/bin/bash
# Run every notebook for one dataset in the right order, then rebuild report.md.
#
# Usage (from the project folder):
#   scripts/run_all.sh                 # KDD 2023 (prepares data_kdd2023/ first if it is missing)
#   scripts/run_all.sh cssrs           # the C-SSRS data (prepares data/ first if it is missing; overwrites runs/)
#   scripts/smoke_test.sh              # the same pipeline on made-up data in a few minutes (no dataset needed)
#
# Steps, in this order (each writes its own results folder):
#   snn            the method (snn_spiking_sprt.ipynb); B1-B3 compare against its results
#   A1             ablation: non-spiking twin                 (snn_spiking_sprt.ipynb with SNN_VARIANT=A1)
#   A8             ablation: time-aware leak                  (SNN_VARIANT=A8; needs timestamps, so KDD 2023 only)
#   A2_1layer      ablation: one LIF layer                    (snn_spiking_sprt.ipynb with SNN_VARIANT=A2_1layer)
#   A2_norec       ablation: no recurrence, R_l = 0           (SNN_VARIANT=A2_norec)
#   A3_T1, A3_T8   ablation: 1 or 8 time steps per post       (SNN_VARIANT=A3_T1 / A3_T8)
#   A4             ablation: output leak γ = 1                (SNN_VARIANT=A4)
#   A6             ablation: roberta-base encoder             (SNN_VARIANT=A6; first run downloads ~500 MB and
#                  encodes the posts once, ~5-10 min on a CPU)
#   B1, B2_oblivious, B2_default, B3    the baselines
#
# Environment:
#   KERNEL=<name>   Jupyter kernel whose Python has torch, transformers, scikit-learn (default: python3).
#                   List kernels with `jupyter kernelspec list`.
#   PYTHON=<path>   Python used for nbconvert, the kernel and the scripts (default: python3). It must have torch,
#                   transformers, scikit-learn, ipykernel and nbconvert: /usr/local/bin/python3 on this Mac.
#   SNN_SMOKE=1     quick check that everything runs (tiny encoder, subset): results tagged smoke_*.
#   SNN_ROOT=<dir>  folder with the data (data_kdd2023/, data/ and the raw files); default: the project folder.
#   SNN_OUT=<dir>   write cache/, runs*/, executed/ and the report to this folder instead of the project folder.
#   ONLY="<steps>"  run only these steps (space- or comma-separated), e.g. ONLY="A2_1layer A2_norec A4".
#   FROM=<step>     start at this step and skip the earlier ones, e.g. FROM=A1 after the SNN notebook has finished.
#
# Keep the log OUTSIDE the OneDrive folder (e.g. > ~/run_all_kdd2023.log): a log file held open there for minutes
# collided with the sync client on 2026-12-09, the write failed and the script stopped after the first notebook.
#
# Executed notebooks are saved to <SNN_OUT>/executed/<dataset>/; the notebooks in the project folder are not modified.
set -euo pipefail
DATASET=${1:-kdd2023}
PY=${PYTHON:-python3}
KERNEL=${KERNEL:-python3}
export SNN_DATASET=$DATASET
ROOT=${SNN_ROOT:-.}
OUT=${SNN_OUT:-.}/executed/$DATASET
STEPS="snn A1 A8 A2_1layer A2_norec A3_T1 A3_T8 A4 A6 B1 B2_oblivious B2_default B3"
ONLY_LIST=$(echo "${ONLY:-}" | tr ',' ' ')

in_list() {  # word "list of words"
  case " $2 " in *" $1 "*) return 0 ;; esac
  return 1
}

# Check the step names before running anything: a typo must not silently skip every step.
for s in ${FROM:-} $ONLY_LIST; do
  if ! in_list "$s" "$STEPS"; then echo "unknown step '$s'; the steps are: $STEPS" >&2; exit 1; fi
done
if [ -n "${FROM:-}" ] && [ -n "$ONLY_LIST" ]; then echo "set FROM or ONLY, not both" >&2; exit 1; fi
if [ "$DATASET" != kdd2023 ] && [ "${FROM:-}" = A8 ]; then echo "A8 does not run on $DATASET: use FROM=A2_1layer" >&2; exit 1; fi
if [ "$DATASET" != kdd2023 ] && in_list A8 "$ONLY_LIST"; then
  echo "note: A8 needs timestamps and is skipped on $DATASET"
fi
mkdir -p "$OUT"

if [ "$DATASET" = kdd2023 ] && [ ! -f "$ROOT/data_kdd2023/posts.csv" ]; then
  "$PY" scripts/prepare_kdd.py "$ROOT/KDD2023_dataset/2301292000_bf_sliding.json" "$ROOT/data_kdd2023/"
fi
if [ "$DATASET" = cssrs ] && [ ! -f "$ROOT/data/posts.csv" ]; then
  "$PY" scripts/prepare_data.py "$ROOT/500_Reddit_users_posts_labels.csv" "$ROOT/data/"
fi

STARTED=1
if [ -n "${FROM:-}" ]; then STARTED=0; fi
run() {  # name notebook [VAR=value ...]
  local name=$1 nb=$2
  shift 2
  if [ -n "$ONLY_LIST" ] && ! in_list "$name" "$ONLY_LIST"; then return 0; fi
  if [ "$STARTED" = 0 ]; then
    if [ "$name" = "$FROM" ]; then STARTED=1; else echo "== $name skipped (FROM=$FROM)"; return 0; fi
  fi
  echo "== $name ($nb) $(date '+%H:%M:%S')"
  env "$@" "$PY" -m jupyter nbconvert --to notebook --execute "$nb" --output-dir "$OUT" --output "$name" \
    --ExecutePreprocessor.kernel_name="$KERNEL" --ExecutePreprocessor.timeout=-1
}

run snn snn_spiking_sprt.ipynb SNN_VARIANT=main      # the method; B1-B3 compare against its results
run A1 snn_spiking_sprt.ipynb SNN_VARIANT=A1         # ablation: non-spiking twin
if [ "$DATASET" = kdd2023 ]; then
  run A8 snn_spiking_sprt.ipynb SNN_VARIANT=A8       # ablation: time-aware leak (needs timestamps)
fi
for v in A2_1layer A2_norec A3_T1 A3_T8 A4 A6; do    # ablations of §6, one change each, from the SNN notebook
  run "$v" snn_spiking_sprt.ipynb SNN_VARIANT="$v"
done
run B1 b1_logreg_baseline.ipynb
run B2_oblivious b2_sprt_tandem.ipynb B2_VARIANT=oblivious
run B2_default b2_sprt_tandem.ipynb B2_VARIANT=default
run B3 b3_snn_full_timeline_ce.ipynb
REPORT_ARGS=(--root "$ROOT" --out-root "${SNN_OUT:-.}")
if [ "${SNN_SMOKE:-0}" = 1 ]; then REPORT_ARGS+=(--smoke); fi   # smoke runs -> report_smoke.md
"$PY" scripts/build_report.py "${REPORT_ARGS[@]}"
echo "done $(date '+%H:%M:%S')"
