#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B trial.py | diff - trial.txt
python3.13 -B - <<'PY' | diff - shared.txt
from circuit import *
w=Counter()
print(project([7,3,3],(((0,1),(1,2)),((0,2),(1,2)),((0,4),(2,1))),[[1,1,9],[0,2],[0,1]],w,8),w)
assert w['hits'] and w['merged']
PY
