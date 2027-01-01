#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/imports548.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny548.py" |diff - "$E/tiny.log"
python3.13 -B "$E/proof548.py" |diff - "$E/proof.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
