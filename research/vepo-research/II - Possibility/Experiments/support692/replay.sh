#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/support692.py" |diff - "$E/main.log"
python3.13 -B "$E/group692.py" |diff - "$E/group.log"
python3.13 -B "$E/cuts692.py" |diff - "$E/cuts.log"
python3.13 -B "$E/disjoint692.py" |diff - "$E/disjoint.log"
python3.13 -B "$E/exact692.py" |diff - "$E/exact.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
