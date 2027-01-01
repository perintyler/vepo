#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/pin676.py" |diff - "$E/pin.log"
python3.13 -B "$E/all676.py" |diff - "$E/all.log"
python3.13 -B "$E/tiny676.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
