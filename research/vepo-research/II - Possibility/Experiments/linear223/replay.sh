#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -B "$E/linear223.py" |diff - "$E/main.log"
python3 -B "$E/others223.py" |diff - "$E/variants.log"
python3.13 -B "$E/verify223.py" |diff - "$E/verify.log"
python3 -B "$E/tiny223.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
