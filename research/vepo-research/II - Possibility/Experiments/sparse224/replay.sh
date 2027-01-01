#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -B "$E/sparse224.py" |diff - "$E/sparse.log"
python3.13 -B "$E/verify224.py" |diff - "$E/exact.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
