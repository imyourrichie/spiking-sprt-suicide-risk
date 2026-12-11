#!/bin/bash
# Get the datasets and prepare them (the repository contains no data).
#
#   scripts/download_data.sh
#
# Reddit C-SSRS (Gaur et al. 2019; Zenodo record 2667859, CC BY 4.0) is public: it is downloaded, checked against its
# SHA-256 and prepared into data/.
# KDD 2023 (Lee et al. 2023) is shared by its authors on request (https://sites.google.com/view/daeun-lee/dataset/kdd-2023)
# and is not in this repository: its use here is governed by an IRB process that does not allow sharing it (README,
# "Data"). Once you have your own approved copy, put 2301292000_bf_sliding.json in KDD2023_dataset/ and run this
# script again to prepare data_kdd2023/ (also checked against its SHA-256). Without it, see README, "Running without
# the KDD 2023 data".
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}

check() {  # file expected-sha256
  local got
  got=$(shasum -a 256 "$1" 2>/dev/null || sha256sum "$1")
  if [ "${got%% *}" != "$2" ]; then
    echo "warning: $1 has SHA-256 ${got%% *}, expected $2; results may differ from report.md" >&2
  fi
}

CSSRS=500_Reddit_users_posts_labels.csv
if [ ! -f "$CSSRS" ]; then
  curl -L --fail -o "$CSSRS" "https://zenodo.org/records/2667859/files/$CSSRS?download=1"
fi
check "$CSSRS" 7be0336be18f5b198f260b46fccab7abf7ddb4dd593c7b57829f7f9a7d765b24
"$PY" scripts/prepare_data.py "$CSSRS" data/

KDD=KDD2023_dataset/2301292000_bf_sliding.json
if [ -f "$KDD" ]; then
  check "$KDD" d6a5e1d9688b3a4aa633b78d3783eee3f65371b503da1edf0949ae255ca4dd5b
  "$PY" scripts/prepare_kdd.py "$KDD" data_kdd2023/
else
  echo "KDD 2023 not found at $KDD. It is not part of this repository (IRB-governed data, see README)."
  echo "Request it from its authors: https://sites.google.com/view/daeun-lee/dataset/kdd-2023"
  echo "Put the file there and run this script again. C-SSRS is ready in data/: scripts/run_all.sh cssrs"
fi
