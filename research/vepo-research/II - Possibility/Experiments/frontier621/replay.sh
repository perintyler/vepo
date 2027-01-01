#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/front621.py" |diff - "$E/front.log"
python3.13 -B "$E/trial621.py" |diff - "$E/trial.log"
python3.13 -B "$E/tiny621.py" |diff - "$E/tiny.log"
python3.13 -B "$E/pack621.py" |diff - "$E/pack.log"
python3.13 -B "$E/merge621.py" |diff - "$E/merge.log"
python3.13 -B "$E/tiny621v.py" |diff - "$E/tinyv.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
