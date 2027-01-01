#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/proof598.py" |diff - "$E/proof.log"
python3.13 -B "$E/verify598.py" |diff - "$E/verify.log"
python3.13 -B "$E/tiny598.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
