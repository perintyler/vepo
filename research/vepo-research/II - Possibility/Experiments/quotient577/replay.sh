#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/fixed577.py" |diff - "$E/fixed.log"
python3.13 -B "$E/brute577.py" |diff - "$E/brute.log"
python3.13 -B "$E/full577.py" |diff - "$E/full.log"
python3.13 -B "$E/final577.py" |diff - "$E/final.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
