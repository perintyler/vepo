#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/online631.py" |diff - "$E/online.log"
python3.13 -B "$E/synth631.py" |diff - "$E/synth.log"
python3.13 -B "$E/verify631.py" |diff - "$E/verify.log"
python3.13 -B "$E/dual631.py" |diff - "$E/dual.log"
python3.13 -B "$E/tiny631.py" |diff - "$E/tiny.log"
python3.13 -B "$E/reads631.py" |diff - "$E/reads.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
